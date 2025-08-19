"""
Dashboard components for the main trading interface
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime, timedelta
from typing import Dict, Any, List
import time

from ..utils.api_client import APIClient
from ..utils.data_formatting import DataFormatter

class DashboardComponents:
    def __init__(self):
        self.api_client = APIClient()
        self.formatter = DataFormatter()
    
    def render_top_metrics(self):
        """Render top-level KPI metrics with auto-refresh"""
        # Header with refresh button
        col1, col2 = st.columns([4, 1])
        with col1:
            st.markdown("### 📊 **Portfolio Overview**")
        with col2:
            if st.button("🔄 Refresh", help="Refresh data manually"):
                st.rerun()
        
        # Get portfolio data with error handling
        try:
            portfolio = self.api_client.get_portfolio_summary()
            quick_stats = self.api_client.get_quick_stats()
        except Exception as e:
            st.error(f"Error fetching data: {e}")
            return
        
        # Enhanced metrics display
        col1, col2, col3, col4, col5 = st.columns(5)
        
        with col1:
            total_capital = portfolio.get('total_capital', 20000)
            st.metric(
                "💰 Total Capital",
                self.formatter.format_currency(total_capital),
                delta=None,
                help="Total capital available for trading"
            )
        
        with col2:
            available_cash = portfolio.get('available_cash', 20000)
            utilization = ((total_capital - available_cash) / total_capital * 100) if total_capital > 0 else 0
            st.metric(
                "💵 Available Cash",
                self.formatter.format_currency(available_cash),
                delta=f"{utilization:.1f}% utilized",
                help="Cash available for new trades"
            )
        
        with col3:
            todays_pnl = portfolio.get('todays_pnl', 0)
            pnl_color = "normal"
            if todays_pnl > 0:
                pnl_color = "normal"
            elif todays_pnl < 0:
                pnl_color = "inverse"
            
            st.metric(
                "📈 Today's P&L",
                self.formatter.format_currency(todays_pnl),
                delta=f"{todays_pnl:+.2f}",
                delta_color=pnl_color,
                help="Profit/Loss for today"
            )
        
        with col4:
            trades_today = quick_stats.get('trades_today', 0)
            max_trades = 3  # Daily limit
            st.metric(
                "🔄 Trades Today",
                f"{trades_today}/{max_trades}",
                delta=f"{max_trades - trades_today} remaining",
                help="Number of trades executed today"
            )
        
        with col5:
            win_rate = quick_stats.get('win_rate', 0)
            win_color = "normal" if win_rate >= 50 else "inverse"
            st.metric(
                "🎯 Win Rate",
                f"{win_rate:.1f}%",
                delta=f"{'Good' if win_rate >= 60 else 'Average' if win_rate >= 40 else 'Poor'}",
                delta_color=win_color,
                help="Percentage of profitable trades"
            )
        
        # Additional stats row
        st.markdown("---")
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            invested = portfolio.get('invested_amount', 0)
            st.metric("📊 Invested", self.formatter.format_currency(invested))
        
        with col2:
            total_pnl = portfolio.get('total_pnl', 0)
            st.metric("💹 Total P&L", self.formatter.format_currency(total_pnl))
        
        with col3:
            avg_profit = quick_stats.get('avg_profit', 0)
            st.metric("📊 Avg Profit", self.formatter.format_currency(avg_profit))
        
        with col4:
            # Connection status
            api_status = "🟢 Connected" if self.api_client.check_bot_health() else "🔴 Disconnected"
            st.metric("🔌 API Status", api_status)
    
    def render_live_chart(self):
        """Render enhanced live price chart with smooth updates"""
        st.subheader("📈 Live Chart - NIFTY 50 (5 Minute)")
        
        # Chart settings in columns
        col1, col2, col3 = st.columns([2, 1, 1])
        
        with col1:
            # Live price ticker
            live_data = self.api_client.get_live_data("NIFTY 50")
            current_price = live_data.get('price', 0)
            change = live_data.get('change', 0)
            change_percent = live_data.get('change_percent', 0)
            
            # Price display with color coding
            price_color = "🟢" if change >= 0 else "🔴"
            st.markdown(f"""
            **Current Price:** {price_color} ₹{current_price:.2f}  
            **Change:** {change:+.2f} ({change_percent:+.2f}%)  
            **Last Update:** {live_data.get('timestamp', 'N/A')}
            """)
        
        with col2:
            # Chart timeframe selector
            timeframe = st.selectbox(
                "Timeframe",
                options=["1minute", "5minute", "15minute", "1hour"],
                index=1,  # Default to 5minute
                key="chart_timeframe"
            )
        
        with col3:
            # Chart period selector
            period = st.selectbox(
                "Period",
                options=["1 Day", "2 Days", "1 Week"],
                index=0,  # Default to 1 Day
                key="chart_period"
            )
            days = {"1 Day": 1, "2 Days": 2, "1 Week": 7}[period]
        
        # Get enhanced chart data
        chart_data = self.api_client.get_chart_data("NIFTY 50", timeframe, days)
        
        if chart_data and len(chart_data) > 0:
            # Create enhanced chart
            fig = self.formatter.create_candlestick_chart(
                chart_data, 
                f"NIFTY 50 - {timeframe.title()} Chart ({period})"
            )
            
            # Display chart with custom config
            config = {
                'displayModeBar': True,
                'displaylogo': False,
                'modeBarButtonsToRemove': ['pan2d', 'lasso2d', 'select2d'],
                'toImageButtonOptions': {
                    'format': 'png',
                    'filename': f'nifty50_{timeframe}',
                    'height': 800,
                    'width': 1200,
                    'scale': 1
                }
            }
            
            st.plotly_chart(fig, use_container_width=True, config=config)
            
            # Chart statistics
            if chart_data:
                latest_candle = chart_data[-1]
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    st.metric("Open", f"₹{latest_candle.get('open', 0):.2f}")
                with col2:
                    st.metric("High", f"₹{latest_candle.get('high', 0):.2f}")
                with col3:
                    st.metric("Low", f"₹{latest_candle.get('low', 0):.2f}")
                with col4:
                    st.metric("Volume", f"{latest_candle.get('volume', 0):,}")
        else:
            # Enhanced placeholder for no data
            st.info("📊 **Chart Loading...** Data will appear when market is open or API is connected")
            
            # Show mock chart structure
            import plotly.graph_objects as go
            fig = go.Figure()
            fig.add_annotation(
                text="� Live Chart Area<br>Real-time NIFTY 50 data will appear here",
                xref="paper", yref="paper",
                x=0.5, y=0.5, xanchor='center', yanchor='middle',
                showarrow=False,
                font=dict(size=16, color="gray")
            )
            fig.update_layout(
                height=400,
                xaxis=dict(showgrid=False, showticklabels=False, zeroline=False),
                yaxis=dict(showgrid=False, showticklabels=False, zeroline=False),
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)'
            )
            st.plotly_chart(fig, use_container_width=True)
        
        # Signal strength in separate column
        col1, col2 = st.columns([3, 1])
        
        with col1:
            st.markdown("### 📊 Market Summary")
            if chart_data:
                latest_candle = chart_data[-1]
                col_a, col_b, col_c, col_d = st.columns(4)
                
                with col_a:
                    st.metric("Open", f"₹{latest_candle.get('open', 0):.2f}")
                with col_b:
                    st.metric("High", f"₹{latest_candle.get('high', 0):.2f}")
                with col_c:
                    st.metric("Low", f"₹{latest_candle.get('low', 0):.2f}")
                with col_d:
                    st.metric("Volume", f"{latest_candle.get('volume', 0):,}")
        
        with col2:
            # Signal strength gauge
            signals = self.api_client.get_signals(1)
            signal_strength = signals[0].get('strength', 0) if signals else 0
            
            gauge_fig = self.formatter.create_signal_strength_gauge(signal_strength)
            st.plotly_chart(gauge_fig, use_container_width=True)
    
    def render_ema_indicators(self):
        """Render EMA indicators section"""
        st.subheader("📈 EMA Indicators")
        
        # Get EMA data
        ema_data = self.api_client.get_ema_indicators()
        
        # Main EMA metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            current_price = ema_data.get('current_price', 0)
            st.metric(
                "💰 Current Price",
                f"₹{current_price:.2f}",
                help="NIFTY 50 current market price"
            )
        
        with col2:
            ema_9 = ema_data.get('ema_9', 0)
            price_vs_ema9 = current_price - ema_9
            ema9_color = "normal" if price_vs_ema9 >= 0 else "inverse"
            st.metric(
                "📊 EMA 9",
                f"₹{ema_9:.2f}",
                delta=f"{price_vs_ema9:+.2f}",
                delta_color=ema9_color,
                help="9-period Exponential Moving Average"
            )
        
        with col3:
            ema_20 = ema_data.get('ema_20', 0)
            price_vs_ema20 = current_price - ema_20
            ema20_color = "normal" if price_vs_ema20 >= 0 else "inverse"
            st.metric(
                "📈 EMA 20",
                f"₹{ema_20:.2f}",
                delta=f"{price_vs_ema20:+.2f}",
                delta_color=ema20_color,
                help="20-period Exponential Moving Average"
            )
        
        with col4:
            ema_200 = ema_data.get('ema_200', 0)
            price_vs_ema200 = current_price - ema_200
            ema200_color = "normal" if price_vs_ema200 >= 0 else "inverse"
            st.metric(
                "📉 EMA 200",
                f"₹{ema_200:.2f}",
                delta=f"{price_vs_ema200:+.2f}",
                delta_color=ema200_color,
                help="200-period Exponential Moving Average (Long-term trend)"
            )
        
        # Trend analysis
        st.markdown("#### 🎯 Trend Analysis")
        trend_analysis = ema_data.get('trend_analysis', {})
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            short_term = trend_analysis.get('short_term', 'Neutral')
            color = "🟢" if short_term == "Bullish" else "🔴" if short_term == "Bearish" else "🟡"
            st.markdown(f"**Short Term:** {color} {short_term}")
            st.caption("Price vs EMA 9")
        
        with col2:
            medium_term = trend_analysis.get('medium_term', 'Neutral')
            color = "🟢" if medium_term == "Bullish" else "🔴" if medium_term == "Bearish" else "🟡"
            st.markdown(f"**Medium Term:** {color} {medium_term}")
            st.caption("EMA 9 vs EMA 20")
        
        with col3:
            long_term = trend_analysis.get('long_term', 'Neutral')
            color = "🟢" if long_term == "Bullish" else "🔴" if long_term == "Bearish" else "🟡"
            st.markdown(f"**Long Term:** {color} {long_term}")
            st.caption("EMA 20 vs EMA 200")
    
    def render_options_chain(self):
        """Render options chain with delta 40, 50, 60"""
        st.subheader("⚡ Options Chain")
        
        # Get options data
        options_data = self.api_client.get_options_chain()
        
        current_price = options_data.get('current_price', 0)
        atm_strike = options_data.get('atm_strike', 0)
        expiry_date = options_data.get('expiry_date', '')
        
        # Options overview
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("💰 Spot Price", f"₹{current_price:.2f}")
        with col2:
            st.metric("🎯 ATM Strike", f"₹{atm_strike}")
        with col3:
            st.metric("📅 Expiry", expiry_date)
        
        # Options tables side by side
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("#### 🟢 CALL Options")
            calls_data = options_data.get('calls', [])
            
            if calls_data:
                calls_df = pd.DataFrame(calls_data)
                
                # Format the dataframe for display
                calls_display = calls_df.copy()
                calls_display['Strike'] = calls_display['strike'].apply(lambda x: f"₹{x}")
                calls_display['Delta'] = calls_display['delta'].apply(lambda x: f"{x:.2f}")
                calls_display['Premium'] = calls_display['premium'].apply(lambda x: f"₹{x:.2f}")
                calls_display['IV'] = calls_display['iv'].apply(lambda x: f"{x:.1f}%")
                calls_display['Volume'] = calls_display['volume'].apply(lambda x: f"{x:,}")
                
                # Color code based on delta
                def color_delta(val):
                    delta_val = float(val)
                    if delta_val >= 0.6:
                        return 'background-color: #90EE90'  # Light green
                    elif delta_val >= 0.5:
                        return 'background-color: #FFFF99'  # Light yellow
                    elif delta_val >= 0.4:
                        return 'background-color: #FFB6C1'  # Light pink
                    return ''
                
                styled_calls = calls_display[['Strike', 'Delta', 'Premium', 'IV', 'Volume']].style.applymap(
                    color_delta, subset=['Delta']
                )
                
                st.dataframe(styled_calls, use_container_width=True, hide_index=True)
            else:
                st.info("No CALL options data available")
        
        with col2:
            st.markdown("#### 🔴 PUT Options")
            puts_data = options_data.get('puts', [])
            
            if puts_data:
                puts_df = pd.DataFrame(puts_data)
                
                # Format the dataframe for display
                puts_display = puts_df.copy()
                puts_display['Strike'] = puts_display['strike'].apply(lambda x: f"₹{x}")
                puts_display['Delta'] = puts_display['delta'].apply(lambda x: f"{x:.2f}")
                puts_display['Premium'] = puts_display['premium'].apply(lambda x: f"₹{x:.2f}")
                puts_display['IV'] = puts_display['iv'].apply(lambda x: f"{x:.1f}%")
                puts_display['Volume'] = puts_display['volume'].apply(lambda x: f"{x:,}")
                
                # Color code based on delta
                styled_puts = puts_display[['Strike', 'Delta', 'Premium', 'IV', 'Volume']].style.applymap(
                    color_delta, subset=['Delta']
                )
                
                st.dataframe(styled_puts, use_container_width=True, hide_index=True)
            else:
                st.info("No PUT options data available")
        
        # Delta analysis
        st.markdown("#### 📊 Delta Analysis")
        st.info("""
        **Delta Interpretation:**
        - **🟢 Delta ≥ 0.6**: High probability ITM, more sensitive to underlying price movement
        - **🟡 Delta ~0.5**: ATM options, balanced risk/reward
        - **🟥 Delta ≤ 0.4**: Lower probability ITM, higher potential returns with higher risk
        
        **Trading Strategy**: Focus on options with **Delta ≥ 0.50** for breakout/breakdown entries
        """)
    
    def render_recent_signals(self):
        """Render recent trading signals"""
        st.subheader("🎯 Recent Signals")
        
        signals = self.api_client.get_signals(5)
        
        if signals:
            # Create signals dataframe
            signals_df = pd.DataFrame(signals)
            
            # Format for display
            for idx, signal in enumerate(signals):
                signal_type = signal.get('type', 'Unknown')
                timestamp = signal.get('timestamp', '')
                strength = signal.get('strength', 0)
                price = signal.get('price', 0)
                
                # Color coding for signal type
                if signal_type.upper() == 'BUY':
                    signal_color = "🟢"
                elif signal_type.upper() == 'SELL':
                    signal_color = "🔴"
                else:
                    signal_color = "🟡"
                
                # Signal card
                with st.container():
                    col1, col2, col3, col4 = st.columns([1, 2, 1, 1])
                    
                    with col1:
                        st.markdown(f"**{signal_color} {signal_type}**")
                    with col2:
                        st.text(self.formatter.format_timestamp(timestamp))
                    with col3:
                        st.text(f"₹{price:.2f}")
                    with col4:
                        st.progress(strength / 100)
                
                if idx < len(signals) - 1:
                    st.divider()
        else:
            st.info("No recent signals available")
    
    def render_trade_summary(self):
        """Render today's trade summary"""
        st.subheader("📊 Today's Summary")
        
        # Get today's trades
        today = datetime.now().strftime('%Y-%m-%d')
        trades = self.api_client.get_trades(start_date=today, end_date=today)
        
        if trades:
            metrics = self.formatter.calculate_performance_metrics(trades)
            
            # Summary metrics
            st.metric("Total Trades", metrics['total_trades'])
            st.metric("Win Rate", f"{metrics['win_rate']:.1f}%")
            st.metric("Total P&L", self.formatter.format_currency(metrics['total_pnl']))
            
            # Best and worst trade
            if metrics['total_trades'] > 0:
                st.markdown("---")
                st.markdown("**Trade Range:**")
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("Best", f"₹{metrics['best_trade']:.2f}")
                with col2:
                    st.metric("Worst", f"₹{metrics['worst_trade']:.2f}")
        else:
            st.info("No trades executed today")
    
    def render_market_status(self):
        """Render market status and session info"""
        st.subheader("🕐 Market Status")
        
        now = datetime.now()
        market_open = now.replace(hour=9, minute=15, second=0, microsecond=0)
        market_close = now.replace(hour=15, minute=30, second=0, microsecond=0)
        
        # Determine market status
        if market_open <= now <= market_close and now.weekday() < 5:
            status = "🟢 OPEN"
            next_event = "Market closes"
            next_time = market_close
        else:
            status = "🔴 CLOSED"
            if now.weekday() >= 5:  # Weekend
                next_monday = now + timedelta(days=(7 - now.weekday()))
                next_time = next_monday.replace(hour=9, minute=15, second=0, microsecond=0)
                next_event = "Market opens"
            elif now < market_open:
                next_time = market_open
                next_event = "Market opens"
            else:
                tomorrow = now + timedelta(days=1)
                next_time = tomorrow.replace(hour=9, minute=15, second=0, microsecond=0)
                next_event = "Market opens"
        
        st.markdown(f"**Status:** {status}")
        
        # Time until next event
        time_diff = next_time - now
        hours, remainder = divmod(time_diff.total_seconds(), 3600)
        minutes, _ = divmod(remainder, 60)
        
        st.markdown(f"**{next_event} in:** {int(hours)}h {int(minutes)}m")
        
        # Trading session info
        st.markdown("---")
        st.markdown("**Trading Hours:**")
        st.text("Regular: 09:15 - 15:30")
        st.text("Bot Active: 09:20 - 10:45")
    
    def render_risk_metrics(self):
        """Render risk assessment metrics"""
        st.subheader("⚠️ Risk Assessment")
        
        # Get current risk metrics
        portfolio = self.api_client.get_portfolio_summary()
        current_positions = portfolio.get('current_positions', [])
        
        # Calculate exposure
        total_capital = portfolio.get('total_capital', 20000)
        invested_amount = portfolio.get('invested_amount', 0)
        exposure_percent = (invested_amount / total_capital * 100) if total_capital > 0 else 0
        
        # Risk metrics
        risk_metrics = {
            'Exposure': min(exposure_percent, 100),
            'Position Size': min(len(current_positions) * 20, 100),
            'Volatility': 45,  # This would come from real calculation
            'Correlation': 30   # This would come from real calculation
        }
        
        # Create risk chart
        risk_fig = self.formatter.create_risk_metrics_chart(risk_metrics)
        st.plotly_chart(risk_fig, use_container_width=True)
        
        # Risk status
        if exposure_percent > 80:
            st.warning("⚠️ High exposure detected")
        elif exposure_percent > 50:
            st.info("ℹ️ Moderate exposure")
        else:
            st.success("✅ Low risk exposure")
        
        # Current positions
        if current_positions:
            st.markdown("**Current Positions:**")
            for pos in current_positions:
                symbol = pos.get('symbol', 'Unknown')
                quantity = pos.get('quantity', 0)
                pnl = pos.get('unrealized_pnl', 0)
                pnl_icon = "🟢" if pnl >= 0 else "🔴"
                
                st.markdown(f"{pnl_icon} {symbol}: {quantity} qty (₹{pnl:+.2f})")
        else:
            st.text("No open positions")
    
    def render_bot_controls(self):
        """Render bot control panel"""
        st.subheader("🤖 Bot Controls")
        
        # Bot status
        status = self.api_client.get_bot_status()
        bot_running = status.get('status') == 'running'
        
        # Control buttons
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("▶️ Start Bot", disabled=bot_running, use_container_width=True):
                if self.api_client.start_bot():
                    st.success("Bot started!")
                    st.rerun()
                else:
                    st.error("Failed to start bot")
        
        with col2:
            if st.button("⏸️ Pause Bot", disabled=not bot_running, use_container_width=True):
                # Pause functionality would be implemented
                st.info("Pause functionality coming soon")
        
        with col3:
            if st.button("⏹️ Stop Bot", disabled=not bot_running, use_container_width=True):
                if self.api_client.stop_bot():
                    st.success("Bot stopped!")
                    st.rerun()
                else:
                    st.error("Failed to stop bot")
        
        # Emergency stop
        if st.button("🚨 EMERGENCY STOP", type="primary", use_container_width=True):
            if self.api_client.stop_bot():
                st.success("Emergency stop executed!")
            else:
                st.error("Emergency stop failed!")
        
        # Bot uptime
        if bot_running:
            uptime = status.get('uptime', 0)
            hours = uptime // 3600
            minutes = (uptime % 3600) // 60
            st.info(f"Uptime: {hours}h {minutes}m")
