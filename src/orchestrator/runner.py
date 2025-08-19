import asyncio
from datetime import datetime, time, timezone
from zoneinfo import ZoneInfo
import logging
from typing import Dict, Optional, List
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, END, START

from src.agents.trend_agent import TrendAgent
from src.agents.signal_analysis.signal_agent import SignalAgent
from src.agents.strategy_validation.validation_agent import ValidationAgent
from src.agents.risk_management.risk_agent import RiskAgent
from src.agents.execution.execution_agent import ExecutionAgent
from src.agents.monitoring.monitor_agent import MonitorAgent
from src.agents.reporting.reporting_agent import ReportingAgent
from src.utils.state import State
from src.infra.redis_cache import redis_client
from src.infra.db import init_db, health_check, AsyncSessionLocal
from src.models.db_models import CandleORM
from src.connectors.kite_ws import CandleAggregator
from src.infra.settings import settings

IST = ZoneInfo("Asia/Kolkata")

class TradingState(TypedDict):
    trend_bias: str
    signal: Optional[Dict]
    validation_result: Optional[Dict]
    trade: Optional[Dict]
    risk_assessment: Optional[Dict]
    execution_result: Optional[Dict]
    monitoring_status: str
    exit_reason: Optional[str]

class Runner:
    """
    Main orchestrator for the AI Trading Bot following MCP patterns
    """
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.state = State()
        self.running = False
        self.aggregator = None
        self.workflow = None
        self.db_available = False
        self.redis_available = False
        self.market_data_available = False
        
        # Initialize agents with proper error handling
        try:
            self.trend = TrendAgent(self.state)
            self.signal = SignalAgent(self.state)
            self.validation = ValidationAgent(self.state)
            self.risk = RiskAgent(self.state)
            self.execution = ExecutionAgent(self.state)
            self.monitor = MonitorAgent(self.state)
            self.reporting = ReportingAgent(self.state)
            
            # Setup workflow
            self._setup_workflow()
            
        except Exception as e:
            self.logger.error(f"Failed to initialize agents: {str(e)}")
            raise e

    def _setup_workflow(self):
        """Setup LangGraph workflow with proper state management"""
        workflow = StateGraph(TradingState)
        
        # Add nodes
        workflow.add_node("trend", self._trend_analysis)
        workflow.add_node("signal", self._signal_analysis)
        workflow.add_node("validation", self._strategy_validation)
        workflow.add_node("risk", self._risk_assessment)
        workflow.add_node("execution", self._trade_execution)
        workflow.add_node("monitoring", self._trade_monitoring)
        workflow.add_node("reporting", self._trade_reporting)
        
        # Define workflow edges
        workflow.add_edge(START, "trend")
        workflow.add_edge("trend", "signal")
        workflow.add_conditional_edges(
            "signal",
            self._should_validate,
            {"validate": "validation", "skip": END}
        )
        workflow.add_conditional_edges(
            "validation",
            self._should_execute,
            {"execute": "risk", "reject": "reporting"}
        )
        workflow.add_edge("risk", "execution")
        workflow.add_conditional_edges(
            "execution",
            self._should_monitor,
            {"monitor": "monitoring", "complete": "reporting"}
        )
        workflow.add_edge("monitoring", "reporting")
        workflow.add_edge("reporting", END)
        
        self.workflow = workflow.compile()

    async def start(self):
        """Start the trading bot with robust initialization following MCP patterns"""
        try:
            self.logger.info("Starting AI Trading Bot...")
            
            # Check infrastructure availability
            await self._check_infrastructure()
            
            # Initialize database if available
            if self.db_available:
                try:
                    await init_db()
                    self.logger.info("Database initialized successfully")
                except Exception as e:
                    self.logger.warning(f"Database initialization failed: {str(e)}")
                    self.db_available = False
            else:
                self.logger.warning("Database not available - continuing without persistence")
            
            # Connect to Redis if available
            if self.redis_available:
                try:
                    await redis_client.connect()
                    self.logger.info("Redis connected successfully")
                except Exception as e:
                    self.logger.warning(f"Redis connection failed: {str(e)}")
                    self.redis_available = False
            else:
                self.logger.warning("Redis not available - continuing without caching")
            
            # Start market data aggregation
            await self._start_market_data()
            
            self.running = True
            self.logger.info("Trading bot started successfully")
            
            # Start main trading loop
            asyncio.create_task(self._trading_loop())
            
        except Exception as e:
            self.logger.error(f"Failed to start trading bot: {str(e)}")
            # Don't raise - let the bot start with limited functionality
            self.running = True

    async def _check_infrastructure(self):
        """Check availability of required infrastructure with proper error handling"""
        # Check database
        try:
            self.db_available = await health_check()
            status = "available" if self.db_available else "not available"
            self.logger.info(f"Database is {status}")
        except Exception as e:
            self.logger.warning(f"Database check failed: {str(e)}")
            self.db_available = False
        
        # Check Redis
        try:
            await redis_client.connect()
            await redis_client.redis.ping()
            self.redis_available = True
            self.logger.info("Redis is available")
        except Exception as e:
            self.logger.warning(f"Redis check failed: {str(e)}")
            self.redis_available = False

    async def _start_market_data(self):
        """Start market data aggregation with graceful fallback"""
        if not settings.ZERODHA_ACCESS_TOKEN:
            self.logger.warning("Zerodha access token not available - using simulated data")
            # Continue with simulated data
        
        try:
            self.aggregator = CandleAggregator(
                access_token=settings.ZERODHA_ACCESS_TOKEN or "demo",
                instruments=[settings.INSTRUMENT_TOKEN]
            )
            await self.aggregator.start()
            self.market_data_available = True
            self.logger.info("Market data aggregation started")
        except Exception as e:
            self.logger.warning(f"Market data startup failed: {str(e)} - continuing without live data")
            self.market_data_available = False

    async def _trading_loop(self):
        """Main trading loop with robust error handling"""
        while self.running:
            try:
                if self._is_trading_session():
                    initial_state = TradingState(
                        trend_bias="",
                        signal=None,
                        validation_result=None,
                        trade=None,
                        risk_assessment=None,
                        execution_result=None,
                        monitoring_status="idle",
                        exit_reason=None
                    )
                    
                    # Run workflow with error handling
                    try:
                        result = await self.workflow.ainvoke(initial_state)
                        self.logger.debug(f"Workflow completed: {result.get('monitoring_status', 'unknown')}")
                    except Exception as workflow_error:
                        self.logger.error(f"Workflow execution failed: {str(workflow_error)}")
                
                # Sleep between iterations
                await asyncio.sleep(60)  # Check every minute
                
            except Exception as e:
                self.logger.error(f"Error in trading loop: {str(e)}")
                await asyncio.sleep(60)

    def _is_trading_session(self) -> bool:
        """Check if current time is within trading session"""
        now = datetime.now(IST)
        start_time = time(9, 20)  # 09:20 IST
        end_time = time(10, 45)   # 10:45 IST
        
        return start_time <= now.time() <= end_time

    async def stop(self):
        """Stop the trading bot gracefully"""
        self.logger.info("Stopping trading bot...")
        self.running = False
        
        # Stop market data aggregation
        if self.aggregator:
            try:
                await self.aggregator.stop()
            except Exception as e:
                self.logger.warning(f"Error stopping market data: {str(e)}")
        
        # Close Redis connection
        if self.redis_available:
            try:
                await redis_client.close()
            except Exception as e:
                self.logger.warning(f"Error closing Redis: {str(e)}")
        
        self.logger.info("Trading bot stopped")

    async def status(self) -> Dict:
        """Get current bot status with comprehensive information"""
        return {
            "running": self.running,
            "db_available": self.db_available,
            "redis_available": self.redis_available,
            "market_data_available": self.market_data_available,
            "trading_session": self._is_trading_session(),
            "current_time": datetime.now(IST).isoformat(),
            "session_start": "09:20 IST",
            "session_end": "10:45 IST"
        }

    # Workflow node implementations with proper error handling
    async def _trend_analysis(self, state: TradingState) -> TradingState:
        """Analyze market trend with error handling"""
        try:
            await self.trend.tick()
            state["trend_bias"] = getattr(self.trend.state, 'trend_bias', 'neutral')
            self.logger.debug(f"Trend analysis: {state['trend_bias']}")
            return state
        except Exception as e:
            self.logger.error(f"Trend analysis failed: {str(e)}")
            state["trend_bias"] = "neutral"
            return state

    async def _signal_analysis(self, state: TradingState) -> TradingState:
        """Generate trading signals with error handling"""
        try:
            signal = await self.signal.tick()
            state["signal"] = signal
            if signal:
                self.logger.info(f"Signal generated: {signal.get('direction', 'unknown')}")
            return state
        except Exception as e:
            self.logger.error(f"Signal analysis failed: {str(e)}")
            state["signal"] = None
            return state

    async def _strategy_validation(self, state: TradingState) -> TradingState:
        """Validate trading strategy with GPT-5"""
        try:
            validation = await self.validation.validate_setup(
                state["signal"], 
                state["trend_bias"]
            )
            state["validation_result"] = validation
            
            approved = validation.get("approved", False)
            self.logger.info(f"Strategy validation: {'approved' if approved else 'rejected'}")
            return state
        except Exception as e:
            self.logger.error(f"Strategy validation failed: {str(e)}")
            state["validation_result"] = {"approved": False, "reason": "validation_error"}
            return state

    async def _risk_assessment(self, state: TradingState) -> TradingState:
        """Assess trade risk and position sizing"""
        try:
            risk = await self.risk.assess_risk(state["signal"])
            state["risk_assessment"] = risk
            return state
        except Exception as e:
            self.logger.error(f"Risk assessment failed: {str(e)}")
            state["risk_assessment"] = {"approved": False, "reason": "risk_error"}
            return state

    async def _trade_execution(self, state: TradingState) -> TradingState:
        """Execute trades with proper error handling"""
        try:
            execution = await self.execution.execute_trade(
                state["signal"], 
                state["risk_assessment"]
            )
            state["execution_result"] = execution
            state["trade"] = execution.get("trade")
            
            success = execution.get("success", False)
            self.logger.info(f"Trade execution: {'successful' if success else 'failed'}")
            return state
        except Exception as e:
            self.logger.error(f"Trade execution failed: {str(e)}")
            state["execution_result"] = {"success": False, "error": str(e)}
            return state

    async def _trade_monitoring(self, state: TradingState) -> TradingState:
        """Monitor active trades"""
        try:
            monitoring = await self.monitor.monitor_trade(state["trade"])
            state["monitoring_status"] = monitoring.get("status", "monitoring")
            state["exit_reason"] = monitoring.get("exit_reason")
            return state
        except Exception as e:
            self.logger.error(f"Trade monitoring failed: {str(e)}")
            state["monitoring_status"] = "error"
            return state

    async def _trade_reporting(self, state: TradingState) -> TradingState:
        """Log trades and generate reports"""
        try:
            if state.get("trade") and self.db_available:
                await self.reporting.log_trade(state["trade"])
                self.logger.info("Trade logged to database")
            return state
        except Exception as e:
            self.logger.error(f"Trade reporting failed: {str(e)}")
            return state

    # Conditional edge functions
    def _should_validate(self, state: TradingState) -> str:
        """Determine if signal should be validated"""
        return "validate" if state.get("signal") else "skip"

    def _should_execute(self, state: TradingState) -> str:
        """Determine if trade should be executed"""
        validation = state.get("validation_result", {})
        return "execute" if validation.get("approved", False) else "reject"

    def _should_monitor(self, state: TradingState) -> str:
        """Determine if trade should be monitored"""
        execution = state.get("execution_result", {})
        return "monitor" if execution.get("success", False) else "complete"