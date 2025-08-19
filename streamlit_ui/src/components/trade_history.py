"""
Trade history and reporting components
"""

import streamlit as st
import pandas as pd
from datetime import datetime, timedelta, date
from typing import List, Dict, Any, Optional
import io
import base64

from ..utils.api_client import APIClient
from ..utils.data_formatting import DataFormatter

class TradeHistory:
    def __init__(self):
        self.api_client = APIClient()
        self.formatter = DataFormatter()
    
    def render_filters(self):
        """Render trade history filters"""
        st.subheader("🔍 Filters")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            # Date range filter
            date_range = st.selectbox(
                "Time Period",
                options=["Today", "This Week", "This Month", "Last 30 Days", "Custom Range"],
                index=0
            )
            
            if date_range == "Custom Range":
                start_date = st.date_input("Start Date", value=date.today() - timedelta(days=30))
                end_date = st.date_input("End Date", value=date.today())
            else:
                start_date, end_date = self._get_date_range(date_range)
        
        with col2:
            # Strategy filter
            strategy_filter = st.multiselect(
                "Strategy",
                options=["All", "EMA Pullback", "EMA + PSAR", "Multi-Timeframe", "GPT-5 Enhanced"],
                default=["All"]
            )
        
        with col3:
            # Trade type filter
            trade_type = st.selectbox(
                "Trade Type",
                options=["All", "Profitable", "Loss-making", "Break-even"]
            )
        
        with col4:
            # Symbol filter
            symbol_filter = st.selectbox(
                "Symbol",
                options=["All", "NIFTY 50", "BANKNIFTY", "Other"]
            )
        
        # Store filters in session state
        st.session_state.trade_filters = {
            'start_date': start_date.strftime('%Y-%m-%d') if isinstance(start_date, date) else start_date,
            'end_date': end_date.strftime('%Y-%m-%d') if isinstance(end_date, date) else end_date,
            'strategy': strategy_filter,
            'trade_type': trade_type,
            'symbol': symbol_filter
        }
        
        return st.session_state.trade_filters
    
    def render_trade_table(self):
        """Render the main trade history table"""
        st.subheader("📋 Trade History")
        
        # Get filtered trades
        filters = st.session_state.get('trade_filters', {})
        trades = self._get_filtered_trades(filters)
        
        if not trades:
            st.info("No trades found for the selected filters.")
            return
        
        # Format trades for display
        trades_df = self.formatter.format_trade_table(trades)
        
        # Add color coding for P&L
        def color_pnl(val):
            if isinstance(val, str) and val.startswith('₹'):
                amount = float(val.replace('₹', '').replace(',', ''))
                if amount > 0:
                    return 'background-color: #d4edda; color: #155724'
                elif amount < 0:
                    return 'background-color: #f8d7da; color: #721c24'
            return ''
        
        # Apply styling
        if 'P&L' in trades_df.columns:
            styled_df = trades_df.style.applymap(color_pnl, subset=['P&L'])
            st.dataframe(styled_df, use_container_width=True, height=400)
        else:
            st.dataframe(trades_df, use_container_width=True, height=400)
        
        # Trade summary stats
        self._render_trade_summary_stats(trades)
    
    def render_performance_metrics(self):
        """Render detailed performance metrics"""
        st.subheader("📊 Performance Analysis")
        
        # Get trades for analysis
        filters = st.session_state.get('trade_filters', {})
        trades = self._get_filtered_trades(filters)
        
        if not trades:
            st.info("No performance data available.")
            return
        
        # Calculate metrics
        metrics = self.formatter.calculate_performance_metrics(trades)
        
        # Performance metrics in tabs
        tab1, tab2, tab3, tab4 = st.tabs(["Overview", "P&L Analysis", "Risk Metrics", "Time Analysis"])
        
        with tab1:
            self._render_overview_metrics(metrics)
        
        with tab2:
            self._render_pnl_analysis(trades, metrics)
        
        with tab3:
            self._render_risk_analysis(metrics)
        
        with tab4:
            self._render_time_analysis(trades)
    
    def render_export_options(self):
        """Render data export options"""
        st.subheader("📤 Export Data")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("📄 Export to CSV", use_container_width=True):
                self._export_data("csv")
        
        with col2:
            if st.button("📊 Export to Excel", use_container_width=True):
                self._export_data("excel")
        
        with col3:
            if st.button("📑 Generate PDF Report", use_container_width=True):
                self._generate_pdf_report()
    
    def _get_date_range(self, period: str) -> tuple:
        """Get start and end dates for predefined periods"""
        today = date.today()
        
        if period == "Today":
            return today.strftime('%Y-%m-%d'), today.strftime('%Y-%m-%d')
        elif period == "This Week":
            start = today - timedelta(days=today.weekday())
            return start.strftime('%Y-%m-%d'), today.strftime('%Y-%m-%d')
        elif period == "This Month":
            start = today.replace(day=1)
            return start.strftime('%Y-%m-%d'), today.strftime('%Y-%m-%d')
        elif period == "Last 30 Days":
            start = today - timedelta(days=30)
            return start.strftime('%Y-%m-%d'), today.strftime('%Y-%m-%d')
        else:
            return today.strftime('%Y-%m-%d'), today.strftime('%Y-%m-%d')
    
    def _get_filtered_trades(self, filters: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Get trades with applied filters"""
        start_date = filters.get('start_date')
        end_date = filters.get('end_date')
        
        # Get trades from API
        trades = self.api_client.get_trades(start_date=start_date, end_date=end_date)
        
        # Apply additional filters
        if filters.get('trade_type') and filters['trade_type'] != 'All':
            if filters['trade_type'] == 'Profitable':
                trades = [t for t in trades if t.get('pnl', 0) > 0]
            elif filters['trade_type'] == 'Loss-making':
                trades = [t for t in trades if t.get('pnl', 0) < 0]
            elif filters['trade_type'] == 'Break-even':
                trades = [t for t in trades if t.get('pnl', 0) == 0]
        
        if filters.get('strategy') and 'All' not in filters['strategy']:
            trades = [t for t in trades if t.get('strategy') in filters['strategy']]
        
        return trades
    
    def _render_trade_summary_stats(self, trades: List[Dict[str, Any]]):
        """Render quick summary statistics"""
        st.markdown("---")
        st.markdown("**Quick Summary:**")
        
        col1, col2, col3, col4, col5 = st.columns(5)
        
        total_trades = len(trades)
        profitable_trades = len([t for t in trades if t.get('pnl', 0) > 0])
        total_pnl = sum(t.get('pnl', 0) for t in trades)
        win_rate = (profitable_trades / total_trades * 100) if total_trades > 0 else 0
        avg_pnl = total_pnl / total_trades if total_trades > 0 else 0
        
        with col1:
            st.metric("Total Trades", total_trades)
        with col2:
            st.metric("Profitable", profitable_trades)
        with col3:
            st.metric("Win Rate", f"{win_rate:.1f}%")
        with col4:
            st.metric("Total P&L", f"₹{total_pnl:.2f}")
        with col5:
            st.metric("Avg P&L", f"₹{avg_pnl:.2f}")
    
    def _render_overview_metrics(self, metrics: Dict[str, Any]):
        """Render overview performance metrics"""
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Total Trades", metrics['total_trades'])
            st.metric("Winning Trades", metrics['winning_trades'])
            st.metric("Losing Trades", metrics['losing_trades'])
        
        with col2:
            st.metric("Win Rate", f"{metrics['win_rate']:.1f}%")
            st.metric("Profit Factor", f"{metrics['profit_factor']:.2f}")
            st.metric("Total P&L", f"₹{metrics['total_pnl']:.2f}")
        
        with col3:
            st.metric("Average Profit", f"₹{metrics['avg_profit']:.2f}")
            st.metric("Average Loss", f"₹{metrics['avg_loss']:.2f}")
            st.metric("Max Drawdown", f"₹{metrics['max_drawdown']:.2f}")
    
    def _render_pnl_analysis(self, trades: List[Dict[str, Any]], metrics: Dict[str, Any]):
        """Render P&L analysis with charts"""
        if not trades:
            return
        
        # P&L distribution chart
        pnl_values = [t.get('pnl', 0) for t in trades]
        
        col1, col2 = st.columns(2)
        
        with col1:
            # P&L histogram
            import plotly.express as px
            fig_hist = px.histogram(
                x=pnl_values,
                nbins=20,
                title="P&L Distribution",
                labels={'x': 'P&L (₹)', 'y': 'Number of Trades'}
            )
            st.plotly_chart(fig_hist, use_container_width=True)
        
        with col2:
            # Cumulative P&L chart
            pnl_fig = self.formatter.create_pnl_chart(trades)
            st.plotly_chart(pnl_fig, use_container_width=True)
        
        # Best and worst trades
        st.markdown("**Trade Extremes:**")
        col1, col2 = st.columns(2)
        
        with col1:
            st.metric("Best Trade", f"₹{metrics['best_trade']:.2f}")
        with col2:
            st.metric("Worst Trade", f"₹{metrics['worst_trade']:.2f}")
    
    def _render_risk_analysis(self, metrics: Dict[str, Any]):
        """Render risk analysis metrics"""
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**Risk Metrics:**")
            st.metric("Max Drawdown", f"₹{metrics['max_drawdown']:.2f}")
            st.metric("Profit Factor", f"{metrics['profit_factor']:.2f}")
            
            # Risk assessment
            if metrics['max_drawdown'] > 5000:
                st.warning("⚠️ High drawdown detected")
            elif metrics['max_drawdown'] > 2000:
                st.info("ℹ️ Moderate drawdown")
            else:
                st.success("✅ Low drawdown")
        
        with col2:
            st.markdown("**Risk-Reward Analysis:**")
            if metrics['avg_profit'] > 0 and metrics['avg_loss'] < 0:
                risk_reward = abs(metrics['avg_profit'] / metrics['avg_loss'])
                st.metric("Risk-Reward Ratio", f"1:{risk_reward:.2f}")
            
            if metrics['profit_factor'] > 1.5:
                st.success("✅ Good profit factor")
            elif metrics['profit_factor'] > 1.0:
                st.info("ℹ️ Moderate profit factor")
            else:
                st.error("❌ Poor profit factor")
    
    def _render_time_analysis(self, trades: List[Dict[str, Any]]):
        """Render time-based analysis"""
        if not trades:
            return
        
        # Convert to DataFrame for analysis
        df = pd.DataFrame(trades)
        
        if 'entry_time' in df.columns:
            df['entry_time'] = pd.to_datetime(df['entry_time'])
            df['hour'] = df['entry_time'].dt.hour
            df['day_of_week'] = df['entry_time'].dt.day_name()
            
            col1, col2 = st.columns(2)
            
            with col1:
                # P&L by hour
                hourly_pnl = df.groupby('hour')['pnl'].mean()
                import plotly.express as px
                fig_hour = px.bar(
                    x=hourly_pnl.index,
                    y=hourly_pnl.values,
                    title="Average P&L by Hour",
                    labels={'x': 'Hour', 'y': 'Average P&L (₹)'}
                )
                st.plotly_chart(fig_hour, use_container_width=True)
            
            with col2:
                # P&L by day of week
                daily_pnl = df.groupby('day_of_week')['pnl'].mean()
                fig_day = px.bar(
                    x=daily_pnl.index,
                    y=daily_pnl.values,
                    title="Average P&L by Day",
                    labels={'x': 'Day', 'y': 'Average P&L (₹)'}
                )
                st.plotly_chart(fig_day, use_container_width=True)
        
        # Performance heatmap
        if len(trades) > 10:  # Only show if sufficient data
            heatmap_fig = self.formatter.create_performance_heatmap(df)
            st.plotly_chart(heatmap_fig, use_container_width=True)
    
    def _export_data(self, format_type: str):
        """Export trade data in specified format"""
        filters = st.session_state.get('trade_filters', {})
        
        try:
            if format_type == "csv":
                data = self.api_client.export_trades("csv", 
                                                   filters.get('start_date'), 
                                                   filters.get('end_date'))
                if data:
                    st.download_button(
                        label="📥 Download CSV",
                        data=data,
                        file_name=f"trades_{datetime.now().strftime('%Y%m%d')}.csv",
                        mime="text/csv"
                    )
            elif format_type == "excel":
                # For Excel, we'll create it locally
                trades = self._get_filtered_trades(filters)
                if trades:
                    df = self.formatter.format_trade_table(trades)
                    
                    # Create Excel file in memory
                    output = io.BytesIO()
                    with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
                        df.to_excel(writer, sheet_name='Trades', index=False)
                    
                    st.download_button(
                        label="📥 Download Excel",
                        data=output.getvalue(),
                        file_name=f"trades_{datetime.now().strftime('%Y%m%d')}.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                    )
        except Exception as e:
            st.error(f"Export failed: {str(e)}")
    
    def _generate_pdf_report(self):
        """Generate comprehensive PDF report"""
        st.info("📑 PDF report generation coming soon...")
        # This would integrate with a PDF generation library
        # to create comprehensive trading reports
