import logging
from typing import Dict, Optional
from datetime import datetime, time
from zoneinfo import ZoneInfo

IST = ZoneInfo("Asia/Kolkata")

class MonitorAgent:
    def __init__(self, state):
        self.state = state
        self.logger = logging.getLogger(__name__)
        
    def _check_time_based_exit(self, trade: Dict) -> bool:
        """Check if we should exit based on time rules"""
        current_time = datetime.now(IST).time()
        
        # Force exit at 10:45 IST
        if current_time >= time(10, 45):
            self.logger.info("Time-based exit triggered (session end)")
            return True
            
        # Exit if position held > 30 minutes
        entry_time = datetime.fromisoformat(trade["entry_time"].replace('Z', '+00:00'))
        if entry_time.tzinfo is None:
            entry_time = entry_time.replace(tzinfo=IST)
        current_dt = datetime.now(IST)
        if (current_dt - entry_time).seconds > 1800:  # 30 minutes
            self.logger.info("Time-based exit triggered (max hold time)")
            return True
            
        return False
        
    def _check_technical_exit(self, trade: Dict) -> bool:
        """Check if we should exit based on technical conditions"""
        if len(self.state.candles_1m) < 3:
            return False
            
        current_price = self.state.candles_1m[-1].close
        prev_candle = self.state.candles_1m[-2]
        
        # Exit if trend changes against us
        if trade["direction"] == "LONG" and self.state.trend_bias == "BEAR":
            self.logger.info("Technical exit triggered (trend reversal)")
            return True
            
        if trade["direction"] == "SHORT" and self.state.trend_bias == "BULL":
            self.logger.info("Technical exit triggered (trend reversal)")
            return True
            
        # Exit on momentum loss
        if trade["direction"] == "LONG":
            if current_price < prev_candle.low:
                self.logger.info("Technical exit triggered (momentum loss)")
                return True
        else:  # SHORT
            if current_price > prev_candle.high:
                self.logger.info("Technical exit triggered (momentum loss)")
                return True
                
        return False
        
    def _check_risk_exit(self, trade: Dict) -> bool:
        """Check if we should exit based on risk management"""
        if len(self.state.candles_1m) < 2:
            return False
            
        current_price = self.state.candles_1m[-1].close
        entry_price = trade["filled_price"]
        
        # Trail stop at break-even after 1R profit
        if trade["direction"] == "LONG":
            unrealized_profit = current_price - entry_price
            risk = entry_price - trade["stop_price"]
            if unrealized_profit >= risk and current_price < entry_price:
                self.logger.info("Risk exit triggered (break-even stop)")
                return True
                
        else:  # SHORT
            unrealized_profit = entry_price - current_price
            risk = trade["stop_price"] - entry_price
            if unrealized_profit >= risk and current_price > entry_price:
                self.logger.info("Risk exit triggered (break-even stop)")
                return True
                
        return False
        
    async def check(self, trade: Dict) -> Optional[str]:
        """Check all exit conditions and return exit reason if any"""
        try:
            if self._check_time_based_exit(trade):
                return "TIME_EXIT"
                
            if self._check_technical_exit(trade):
                return "TECHNICAL_EXIT"
                
            if self._check_risk_exit(trade):
                return "RISK_EXIT"
                
            return None
            
        except Exception as e:
            self.logger.error(f"Error checking exit conditions: {str(e)}")
            return None
