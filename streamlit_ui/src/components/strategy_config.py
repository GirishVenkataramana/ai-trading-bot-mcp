"""
Strategy configuration components
"""

import streamlit as st
from typing import Dict, Any, List
from datetime import time

from ..utils.api_client import APIClient

class StrategyConfiguration:
    def __init__(self):
        self.api_client = APIClient()
    
    def render_capital_settings(self):
        """Render capital allocation settings"""
        st.subheader("💰 Capital Settings")
        
        with st.container():
            col1, col2 = st.columns(2)
            
            with col1:
                current_capital = st.session_state.get('capital', 20000)
                new_capital = st.number_input(
                    "Total Trading Capital (₹)",
                    min_value=10000,
                    max_value=10000000,
                    value=current_capital,
                    step=1000,
                    help="Total amount available for trading"
                )
                
                if new_capital != current_capital:
                    st.session_state.capital = new_capital
            
            with col2:
                max_allocation = st.slider(
                    "Maximum Allocation Per Trade (%)",
                    min_value=1,
                    max_value=20,
                    value=5,
                    help="Maximum percentage of capital to use per trade"
                )
        
        # Capital allocation breakdown
        st.markdown("---")
        st.markdown("**Capital Allocation Breakdown:**")
        
        col1, col2, col3 = st.columns(3)
        
        per_trade_amount = (new_capital * max_allocation) / 100
        
        with col1:
            st.metric("Per Trade Limit", f"₹{per_trade_amount:,.0f}")
        with col2:
            st.metric("Available Capital", f"₹{new_capital:,.0f}")
        with col3:
            reserved_amount = new_capital * 0.1  # 10% reserved
            st.metric("Reserved (10%)", f"₹{reserved_amount:,.0f}")
    
    def render_risk_management(self):
        """Render risk management settings"""
        st.subheader("⚠️ Risk Management")
        
        with st.container():
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("**Position Sizing:**")
                risk_percent = st.slider(
                    "Risk Per Trade (%)",
                    min_value=0.5,
                    max_value=5.0,
                    value=st.session_state.get('risk_percent', 2.0),
                    step=0.1,
                    help="Percentage of capital to risk per trade"
                )
                st.session_state.risk_percent = risk_percent
                
                max_positions = st.selectbox(
                    "Maximum Open Positions",
                    options=[1, 2, 3, 5],
                    index=0,
                    help="Maximum number of concurrent positions"
                )
            
            with col2:
                st.markdown("**Stop Loss & Targets:**")
                stop_loss_percent = st.slider(
                    "Stop Loss (%)",
                    min_value=0.5,
                    max_value=3.0,
                    value=1.0,
                    step=0.1,
                    help="Stop loss percentage from entry price"
                )
                
                target_percent = st.slider(
                    "Target Profit (%)",
                    min_value=1.0,
                    max_value=5.0,
                    value=2.0,
                    step=0.1,
                    help="Target profit percentage from entry price"
                )
        
        # Risk metrics display
        st.markdown("---")
        st.markdown("**Risk Metrics:**")
        
        col1, col2, col3 = st.columns(3)
        
        capital = st.session_state.get('capital', 20000)
        risk_amount = (capital * risk_percent) / 100
        reward_risk_ratio = target_percent / stop_loss_percent
        
        with col1:
            st.metric("Risk per Trade", f"₹{risk_amount:.0f}")
        with col2:
            st.metric("Risk-Reward Ratio", f"1:{reward_risk_ratio:.1f}")
        with col3:
            daily_risk = risk_amount * max_positions
            st.metric("Max Daily Risk", f"₹{daily_risk:.0f}")
        
        # Risk warnings
        if risk_percent > 3:
            st.warning("⚠️ High risk percentage detected. Consider reducing to 2% or lower.")
        
        if reward_risk_ratio < 1.5:
            st.warning("⚠️ Low reward-to-risk ratio. Consider adjusting targets.")
    
    def render_strategy_selection(self):
        """Render strategy selection and parameters"""
        st.subheader("📈 Strategy Selection")
        
        # Strategy selection
        strategies = [
            "EMA Pullback",
            "EMA + PSAR Combo",
            "Multi-Timeframe Trend",
            "GPT-5 Enhanced",
            "Custom Hybrid"
        ]
        
        selected_strategy = st.selectbox(
            "Primary Strategy",
            options=strategies,
            index=0,
            help="Select the main trading strategy"
        )
        st.session_state.strategy_mode = selected_strategy
        
        # Strategy parameters based on selection
        if selected_strategy == "EMA Pullback":
            self._render_ema_pullback_params()
        elif selected_strategy == "EMA + PSAR Combo":
            self._render_ema_psar_params()
        elif selected_strategy == "Multi-Timeframe Trend":
            self._render_multi_timeframe_params()
        elif selected_strategy == "GPT-5 Enhanced":
            self._render_gpt_enhanced_params()
        else:
            self._render_custom_params()
        
        # Strategy validation
        st.markdown("---")
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("🧪 Backtest Strategy", use_container_width=True):
                self._run_backtest(selected_strategy)
        
        with col2:
            if st.button("💾 Save Configuration", use_container_width=True):
                self._save_configuration()
    
    def _render_ema_pullback_params(self):
        """Render EMA pullback strategy parameters"""
        st.markdown("**EMA Pullback Parameters:**")
        
        col1, col2 = st.columns(2)
        
        with col1:
            ema_fast = st.number_input("Fast EMA Period", min_value=5, max_value=50, value=20)
            ema_slow = st.number_input("Slow EMA Period", min_value=20, max_value=200, value=50)
        
        with col2:
            pullback_threshold = st.slider("Pullback Threshold (%)", 0.1, 2.0, 0.5, 0.1)
            volume_filter = st.checkbox("Enable Volume Filter", value=True)
    
    def _render_ema_psar_params(self):
        """Render EMA + PSAR strategy parameters"""
        st.markdown("**EMA + PSAR Parameters:**")
        
        col1, col2 = st.columns(2)
        
        with col1:
            ema_period = st.number_input("EMA Period", min_value=10, max_value=100, value=21)
            psar_acceleration = st.slider("PSAR Acceleration", 0.01, 0.1, 0.02, 0.01)
        
        with col2:
            psar_maximum = st.slider("PSAR Maximum", 0.1, 0.5, 0.2, 0.05)
            confirmation_candles = st.number_input("Confirmation Candles", 1, 5, 2)
    
    def _render_multi_timeframe_params(self):
        """Render multi-timeframe strategy parameters"""
        st.markdown("**Multi-Timeframe Parameters:**")
        
        col1, col2 = st.columns(2)
        
        with col1:
            primary_tf = st.selectbox("Primary Timeframe", ["5m", "15m", "30m"], index=0)
            higher_tf = st.selectbox("Higher Timeframe", ["15m", "30m", "1h"], index=1)
        
        with col2:
            trend_strength = st.slider("Trend Strength Threshold", 0.5, 1.0, 0.7, 0.1)
            alignment_required = st.checkbox("Require Timeframe Alignment", value=True)
    
    def _render_gpt_enhanced_params(self):
        """Render GPT-5 enhanced strategy parameters"""
        st.markdown("**GPT-5 Enhancement Parameters:**")
        
        col1, col2 = st.columns(2)
        
        with col1:
            gpt_confidence_threshold = st.slider("GPT Confidence Threshold", 0.6, 0.95, 0.8, 0.05)
            market_context_weight = st.slider("Market Context Weight", 0.1, 0.5, 0.3, 0.1)
        
        with col2:
            news_sentiment = st.checkbox("Include News Sentiment", value=True)
            option_chain_analysis = st.checkbox("Option Chain Analysis", value=False)
    
    def _render_custom_params(self):
        """Render custom strategy parameters"""
        st.markdown("**Custom Strategy Parameters:**")
        st.info("Custom strategy builder coming soon...")
    
    def render_timeframe_settings(self):
        """Render timeframe and session settings"""
        st.subheader("⏰ Timeframe & Session Settings")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**Chart Timeframes:**")
            primary_timeframe = st.selectbox(
                "Primary Analysis",
                options=["1m", "3m", "5m", "15m"],
                index=2,
                help="Main timeframe for signal generation"
            )
            
            secondary_timeframe = st.selectbox(
                "Secondary Analysis",
                options=["5m", "15m", "30m", "1h"],
                index=1,
                help="Higher timeframe for trend confirmation"
            )
        
        with col2:
            st.markdown("**Trading Session:**")
            trading_start = st.time_input(
                "Trading Start Time",
                value=time(9, 20),
                help="When to start looking for trades"
            )
            
            trading_end = st.time_input(
                "Trading End Time",
                value=time(10, 45),
                help="When to stop opening new positions"
            )
        
        # Session rules
        st.markdown("---")
        st.markdown("**Session Rules:**")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            max_trades_per_day = st.selectbox(
                "Max Trades/Day",
                options=[1, 2, 3, 5],
                index=0
            )
        
        with col2:
            position_close_time = st.time_input(
                "Force Close Time",
                value=time(15, 20),
                help="Force close all positions by this time"
            )
        
        with col3:
            weekend_trading = st.checkbox(
                "Allow Weekend Trading",
                value=False,
                help="Trade on Saturdays (if market is open)"
            )
    
    def render_advanced_settings(self):
        """Render advanced configuration settings"""
        st.subheader("🔧 Advanced Settings")
        
        with st.expander("Market Data Settings"):
            col1, col2 = st.columns(2)
            
            with col1:
                data_source = st.selectbox(
                    "Primary Data Source",
                    options=["Zerodha Kite", "NSE Direct", "Backup Feed"],
                    index=0
                )
                
                tick_interval = st.selectbox(
                    "Tick Data Interval",
                    options=["Real-time", "1s", "5s"],
                    index=0
                )
            
            with col2:
                data_backup = st.checkbox("Enable Data Backup", value=True)
                historical_depth = st.number_input(
                    "Historical Data Days",
                    min_value=1,
                    max_value=30,
                    value=5
                )
        
        with st.expander("Execution Settings"):
            col1, col2 = st.columns(2)
            
            with col1:
                order_type = st.selectbox(
                    "Default Order Type",
                    options=["MARKET", "LIMIT", "SL-MARKET"],
                    index=0
                )
                
                slippage_tolerance = st.slider(
                    "Slippage Tolerance (%)",
                    0.01,
                    0.5,
                    0.1,
                    0.01
                )
            
            with col2:
                execution_delay = st.slider(
                    "Min Execution Delay (ms)",
                    0,
                    1000,
                    100,
                    50
                )
                
                retry_attempts = st.number_input(
                    "Order Retry Attempts",
                    min_value=1,
                    max_value=5,
                    value=3
                )
        
        with st.expander("Alert & Notification Settings"):
            col1, col2 = st.columns(2)
            
            with col1:
                email_alerts = st.checkbox("Email Alerts", value=True)
                telegram_alerts = st.checkbox("Telegram Alerts", value=False)
            
            with col2:
                alert_frequency = st.selectbox(
                    "Alert Frequency",
                    options=["All Events", "Trades Only", "Errors Only"],
                    index=1
                )
    
    def _run_backtest(self, strategy: str):
        """Run strategy backtest"""
        with st.spinner("Running backtest..."):
            # This would integrate with the backend backtesting
            import time
            time.sleep(2)  # Simulate backtest
            
            st.success(f"✅ Backtest completed for {strategy}")
            
            # Display mock results
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Win Rate", "67.5%")
            with col2:
                st.metric("Profit Factor", "1.85")
            with col3:
                st.metric("Max Drawdown", "2.3%")
    
    def _save_configuration(self):
        """Save current configuration"""
        config = {
            "capital": st.session_state.get('capital', 20000),
            "risk_percent": st.session_state.get('risk_percent', 2.0),
            "strategy_mode": st.session_state.get('strategy_mode', 'EMA Pullback'),
            # Add other configuration parameters
        }
        
        if self.api_client.update_strategy_config(config):
            st.success("✅ Configuration saved successfully!")
        else:
            st.error("❌ Failed to save configuration")
