"""
Streamlit Trading Bot UI - Main Application
Comprehensive dashboard for AI trading bot monitoring and control
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import asyncio
import httpx
import time
from typing import Dict, List, Any
import json

# Page configuration
st.set_page_config(
    page_title="AI Trading Bot Dashboard",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Import custom components
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.components.dashboard import DashboardComponents
from src.components.strategy_config import StrategyConfiguration
from src.components.trade_history import TradeHistory
from src.components.gpt_insights import GPTInsights
from src.utils.api_client import APIClient
from src.utils.data_formatting import DataFormatter

class TradingBotUI:
    def __init__(self):
        self.api_client = APIClient()
        self.dashboard = DashboardComponents()
        self.strategy_config = StrategyConfiguration()
        self.trade_history = TradeHistory()
        self.gpt_insights = GPTInsights()
        self.data_formatter = DataFormatter()
        
        # Initialize session state
        self._init_session_state()
    
    def _init_session_state(self):
        """Initialize Streamlit session state variables"""
        if 'bot_status' not in st.session_state:
            st.session_state.bot_status = 'Stopped'
        if 'capital' not in st.session_state:
            st.session_state.capital = 20000
        if 'risk_percent' not in st.session_state:
            st.session_state.risk_percent = 2.0
        if 'strategy_mode' not in st.session_state:
            st.session_state.strategy_mode = 'EMA Pullback'
        if 'auto_trade' not in st.session_state:
            st.session_state.auto_trade = False
        if 'last_update' not in st.session_state:
            st.session_state.last_update = datetime.now()
        if 'auto_refresh' not in st.session_state:
            st.session_state.auto_refresh = True
        if 'refresh_interval' not in st.session_state:
            st.session_state.refresh_interval = 10  # seconds
    
    def main(self):
        """Main application entry point"""
        # Custom CSS for better styling
        self._inject_custom_css()
        
        # Auto-refresh functionality
        self._setup_auto_refresh()
        
        # Sidebar navigation
        self._render_sidebar()
        
        # Main content area based on selected page
        if st.session_state.get('current_page', 'Dashboard') == 'Dashboard':
            self._render_dashboard()
        elif st.session_state.current_page == 'Strategy Configuration':
            self._render_strategy_config()
        elif st.session_state.current_page == 'Trade History':
            self._render_trade_history()
        elif st.session_state.current_page == 'GPT-5 Insights':
            self._render_gpt_insights()
    
    def _setup_auto_refresh(self):
        """Setup auto-refresh functionality"""
        # Auto-refresh controls in sidebar
        with st.sidebar:
            st.markdown("---")
            st.markdown("### 🔄 Auto Refresh")
            
            # Toggle checkbox
            auto_refresh = st.checkbox(
                "Enable Auto Refresh", 
                value=st.session_state.auto_refresh,
                help="Automatically refresh dashboard data"
            )
            st.session_state.auto_refresh = auto_refresh
            
            if auto_refresh:
                # Refresh interval selector
                refresh_options = {
                    "5 seconds": 5,
                    "10 seconds": 10,
                    "30 seconds": 30,
                    "1 minute": 60
                }
                
                selected_interval = st.selectbox(
                    "Refresh Interval",
                    options=list(refresh_options.keys()),
                    index=1,  # Default to 10 seconds
                    key="refresh_interval_selector"
                )
                st.session_state.refresh_interval = refresh_options[selected_interval]
                
                # Auto-refresh using Streamlit's rerun
                time.sleep(st.session_state.refresh_interval)
                st.rerun()
            
            # Manual refresh button
            if st.button("🔄 Refresh Now", use_container_width=True):
                st.session_state.last_update = datetime.now()
                st.rerun()
            
            # Last update timestamp
            st.caption(f"Last updated: {st.session_state.last_update.strftime('%H:%M:%S')}")
    
    def _inject_custom_css(self):
        """Inject custom CSS for better UI styling"""
        st.markdown("""
        <style>
        .main-header {
            font-size: 2.5rem;
            font-weight: bold;
            text-align: center;
            margin-bottom: 2rem;
            color: #1f77b4;
        }
        
        .metric-card {
            background-color: #f0f2f6;
            padding: 1rem;
            border-radius: 0.5rem;
            border-left: 4px solid #1f77b4;
            margin: 0.5rem 0;
        }
        
        .status-running {
            color: #28a745;
            font-weight: bold;
        }
        
        .status-stopped {
            color: #dc3545;
            font-weight: bold;
        }
        
        .alert-box {
            padding: 1rem;
            border-radius: 0.5rem;
            margin: 1rem 0;
        }
        
        .alert-success {
            background-color: #d4edda;
            border: 1px solid #c3e6cb;
            color: #155724;
        }
        
        .alert-warning {
            background-color: #fff3cd;
            border: 1px solid #ffeeba;
            color: #856404;
        }
        
        .alert-danger {
            background-color: #f8d7da;
            border: 1px solid #f5c6cb;
            color: #721c24;
        }
        
        .sidebar-section {
            margin: 1rem 0;
            padding: 1rem;
            border-radius: 0.5rem;
            background-color: #f8f9fa;
        }
        </style>
        """, unsafe_allow_html=True)
    
    def _render_sidebar(self):
        """Render the sidebar navigation and controls"""
        with st.sidebar:
            st.markdown('<h1 class="main-header">🤖 AI Trading Bot</h1>', unsafe_allow_html=True)
            
            # Navigation
            st.markdown("### Navigation")
            pages = ['Dashboard', 'Strategy Configuration', 'Trade History', 'GPT-5 Insights']
            current_page = st.selectbox("Select Page", pages, key='current_page')
            
            st.markdown("---")
            
            # Quick Controls
            st.markdown("### Quick Controls")
            
            # Bot Status
            status_color = "status-running" if st.session_state.bot_status == 'Running' else "status-stopped"
            st.markdown(f'**Status:** <span class="{status_color}">{st.session_state.bot_status}</span>', 
                       unsafe_allow_html=True)
            
            # Start/Stop buttons
            col1, col2 = st.columns(2)
            with col1:
                if st.button("▶️ Start", use_container_width=True):
                    self._start_bot()
            with col2:
                if st.button("⏹️ Stop", use_container_width=True):
                    self._stop_bot()
            
            st.markdown("---")
            
            # Connection Status
            st.markdown("### Connection Status")
            connection_status = self._check_connections()
            
            for service, status in connection_status.items():
                icon = "🟢" if status else "🔴"
                st.markdown(f"{icon} {service}")
            
            st.markdown("---")
            
            # Quick Stats
            st.markdown("### Quick Stats")
            stats = self._get_quick_stats()
            
            st.metric("Available Capital", f"₹{stats.get('capital', 0):,.2f}")
            st.metric("Today's P/L", f"₹{stats.get('todays_pnl', 0):,.2f}")
            st.metric("Trades Today", stats.get('trades_today', 0))
            
            # Auto-refresh toggle
            st.markdown("---")
            
            col1, col2 = st.columns([3, 1])
            with col1:
                auto_refresh = st.checkbox("Auto Refresh", value=False)
            with col2:
                if st.button("🔄 Refresh"):
                    st.rerun()
            
            if auto_refresh:
                # Initialize refresh timer
                if 'refresh_timer' not in st.session_state:
                    st.session_state.refresh_timer = time.time()
                
                # Check if 30 seconds have passed
                elapsed = time.time() - st.session_state.refresh_timer
                remaining = max(0, 30 - elapsed)
                
                if remaining > 0:
                    st.caption(f"⏱️ Next refresh in {remaining:.0f}s")
                else:
                    st.session_state.refresh_timer = time.time()
                    st.rerun()
    
    def _render_dashboard(self):
        """Render the main dashboard page"""
        st.markdown('<h1 class="main-header">📊 Trading Dashboard</h1>', unsafe_allow_html=True)
        
        # Top metrics row
        self.dashboard.render_top_metrics()
        
        # Main content in tabs for better organization
        tab1, tab2, tab3, tab4 = st.tabs(["📈 Charts & Signals", "📊 EMAs & Trends", "⚡ Options Chain", "💼 Portfolio"])
        
        with tab1:
            # Live chart and signals
            col1, col2 = st.columns([2, 1])
            
            with col1:
                # Live chart
                self.dashboard.render_live_chart()
            
            with col2:
                # Recent signals
                self.dashboard.render_recent_signals()
        
        with tab2:
            # EMA indicators and trend analysis
            self.dashboard.render_ema_indicators()
        
        with tab3:
            # Options chain with delta analysis
            self.dashboard.render_options_chain()
        
        with tab4:
            # Portfolio and trade summary
            col1, col2 = st.columns(2)
            
            with col1:
                # Trade summary
                self.dashboard.render_trade_summary()
            
            with col2:
                # Market status and risk metrics
                self.dashboard.render_market_status()
                self.dashboard.render_risk_metrics()
    
    def _render_strategy_config(self):
        """Render the strategy configuration page"""
        st.markdown('<h1 class="main-header">⚙️ Strategy Configuration</h1>', unsafe_allow_html=True)
        
        self.strategy_config.render_capital_settings()
        self.strategy_config.render_risk_management()
        self.strategy_config.render_strategy_selection()
        self.strategy_config.render_timeframe_settings()
        self.strategy_config.render_advanced_settings()
    
    def _render_trade_history(self):
        """Render the trade history page"""
        st.markdown('<h1 class="main-header">📋 Trade History & Reports</h1>', unsafe_allow_html=True)
        
        self.trade_history.render_filters()
        self.trade_history.render_trade_table()
        self.trade_history.render_performance_metrics()
        self.trade_history.render_export_options()
    
    def _render_gpt_insights(self):
        """Render the GPT-5 insights page"""
        st.markdown('<h1 class="main-header">🧠 GPT-5 Insights</h1>', unsafe_allow_html=True)
        
        self.gpt_insights.render_current_analysis()
        self.gpt_insights.render_validation_history()
        self.gpt_insights.render_market_sentiment()
        self.gpt_insights.render_strategy_suggestions()
    
    def _start_bot(self):
        """Start the trading bot"""
        try:
            response = self.api_client.start_bot()
            if response:
                st.session_state.bot_status = 'Running'
                st.success("✅ Trading bot started successfully!")
            else:
                st.error("❌ Failed to start trading bot")
        except Exception as e:
            st.error(f"❌ Error starting bot: {str(e)}")
    
    def _stop_bot(self):
        """Stop the trading bot"""
        try:
            response = self.api_client.stop_bot()
            if response:
                st.session_state.bot_status = 'Stopped'
                st.success("✅ Trading bot stopped successfully!")
            else:
                st.error("❌ Failed to stop trading bot")
        except Exception as e:
            st.error(f"❌ Error stopping bot: {str(e)}")
    
    def _check_connections(self) -> Dict[str, bool]:
        """Check status of various service connections"""
        return {
            "Trading Bot API": self.api_client.check_bot_health(),
            "Zerodha Kite": self.api_client.check_zerodha_connection(),
            "Database": self.api_client.check_database_connection(),
            "Redis Cache": self.api_client.check_redis_connection()
        }
    
    def _get_quick_stats(self) -> Dict[str, Any]:
        """Get quick statistics for sidebar"""
        try:
            return self.api_client.get_quick_stats()
        except Exception:
            return {
                'capital': st.session_state.capital,
                'todays_pnl': 0.0,
                'trades_today': 0
            }

# Application entry point
if __name__ == "__main__":
    app = TradingBotUI()
    app.main()
