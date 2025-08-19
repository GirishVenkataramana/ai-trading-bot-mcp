"""
Data formatting utilities for the Streamlit UI
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots

class DataFormatter:
    def __init__(self):
        pass
    
    def format_currency(self, amount: float) -> str:
        """Format currency with Indian Rupee symbol"""
        if amount >= 10000000:  # 1 crore
            return f"₹{amount/10000000:.2f}Cr"
        elif amount >= 100000:  # 1 lakh
            return f"₹{amount/100000:.2f}L"
        elif amount >= 1000:  # 1 thousand
            return f"₹{amount/1000:.1f}K"
        else:
            return f"₹{amount:.2f}"
    
    def format_percentage(self, value: float, decimals: int = 2) -> str:
        """Format percentage with proper sign and color"""
        formatted = f"{value:.{decimals}f}%"
        return formatted
    
    def format_timestamp(self, timestamp: str) -> str:
        """Format timestamp for display"""
        try:
            dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
            return dt.strftime("%H:%M:%S")
        except:
            return timestamp
    
    def format_date(self, date_str: str) -> str:
        """Format date for display"""
        try:
            dt = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
            return dt.strftime("%d-%m-%Y")
        except:
            return date_str
    
    def create_candlestick_chart(self, data: List[Dict[str, Any]], 
                                title: str = "NIFTY 50 Price Chart") -> go.Figure:
        """Create enhanced candlestick chart with improved performance and indicators"""
        if not data:
            return self._create_empty_chart(title)
        
        df = pd.DataFrame(data)
        
        # Ensure proper datetime conversion
        if 'timestamp' in df.columns:
            df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        # Limit data for better performance (last 100 candles)
        if len(df) > 100:
            df = df.tail(100)
        
        # Create subplots with better spacing
        fig = make_subplots(
            rows=3, cols=1,
            shared_xaxes=True,
            vertical_spacing=0.02,
            row_heights=[0.6, 0.2, 0.2],
            subplot_titles=("NIFTY 50 - 5 Minute Chart", "Volume", "RSI"),
            specs=[[{"secondary_y": True}], [{}], [{}]]
        )
        
        # Enhanced Candlestick chart
        fig.add_trace(
            go.Candlestick(
                x=df['timestamp'],
                open=df['open'],
                high=df['high'],
                low=df['low'],
                close=df['close'],
                name="NIFTY 50",
                increasing_line_color='#26a69a',
                decreasing_line_color='#ef5350',
                increasing_fillcolor='rgba(38, 166, 154, 0.8)',
                decreasing_fillcolor='rgba(239, 83, 80, 0.8)',
                line=dict(width=1),
                showlegend=False
            ),
            row=1, col=1
        )
        
        # Calculate and add EMA 20
        if len(df) >= 20:
            df['ema_20'] = df['close'].ewm(span=20).mean()
            fig.add_trace(
                go.Scatter(
                    x=df['timestamp'],
                    y=df['ema_20'],
                    mode='lines',
                    name='EMA 20',
                    line=dict(color='#2196F3', width=2),
                    opacity=0.8
                ),
                row=1, col=1
            )
        
        # Calculate and add EMA 50
        if len(df) >= 50:
            df['ema_50'] = df['close'].ewm(span=50).mean()
            fig.add_trace(
                go.Scatter(
                    x=df['timestamp'],
                    y=df['ema_50'],
                    mode='lines',
                    name='EMA 50',
                    line=dict(color='#FF9800', width=2),
                    opacity=0.8
                ),
                row=1, col=1
            )
        
        # Enhanced Volume chart with color coding
        volume_colors = ['green' if close >= open else 'red' 
                        for close, open in zip(df['close'], df['open'])]
        
        fig.add_trace(
            go.Bar(
                x=df['timestamp'],
                y=df['volume'],
                name='Volume',
                marker=dict(
                    color=volume_colors,
                    opacity=0.6
                ),
                showlegend=False
            ),
            row=2, col=1
        )
        
        # Calculate and add RSI
        if len(df) >= 14:
            delta = df['close'].diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
            rs = gain / loss
            df['rsi'] = 100 - (100 / (1 + rs))
            
            fig.add_trace(
                go.Scatter(
                    x=df['timestamp'],
                    y=df['rsi'],
                    mode='lines',
                    name='RSI',
                    line=dict(color='purple', width=2),
                    showlegend=False
                ),
                row=3, col=1
            )
            
            # Add RSI overbought/oversold lines
            fig.add_hline(y=70, line_dash="dash", line_color="red", 
                         opacity=0.5, row=3, col=1)
            fig.add_hline(y=30, line_dash="dash", line_color="green", 
                         opacity=0.5, row=3, col=1)
        
        # Current price annotation
        if not df.empty:
            current_price = df['close'].iloc[-1]
            current_time = df['timestamp'].iloc[-1]
            
            fig.add_annotation(
                x=current_time,
                y=current_price,
                text=f"₹{current_price:.2f}",
                showarrow=True,
                arrowhead=2,
                arrowsize=1,
                arrowwidth=2,
                arrowcolor="blue",
                ax=20,
                ay=-30,
                bgcolor="rgba(255,255,255,0.8)",
                bordercolor="blue",
                borderwidth=1,
                row=1, col=1
            )
        
        # Enhanced layout
        fig.update_layout(
            title=dict(
                text=title,
                font=dict(size=20, color='#1f77b4'),
                x=0.5
            ),
            xaxis_rangeslider_visible=False,
            height=800,
            showlegend=True,
            template="plotly_white",
            margin=dict(l=50, r=50, t=80, b=50),
            font=dict(size=12),
            plot_bgcolor='rgba(245,245,245,0.9)'
        )
        
        # Update axes
        fig.update_yaxes(title_text="Price (₹)", row=1, col=1, tickformat='.2f')
        fig.update_yaxes(title_text="Volume", row=2, col=1, tickformat='.0s')
        fig.update_yaxes(title_text="RSI", row=3, col=1, range=[0, 100])
        fig.update_xaxes(title_text="Time", row=3, col=1)
        
        # Remove x-axis labels for top charts
        fig.update_xaxes(showticklabels=False, row=1, col=1)
        fig.update_xaxes(showticklabels=False, row=2, col=1)
        
        return fig
    
    def create_pnl_chart(self, trades: List[Dict[str, Any]]) -> go.Figure:
        """Create P&L chart"""
        if not trades:
            return self._create_empty_chart("P&L Chart")
        
        df = pd.DataFrame(trades)
        df['cumulative_pnl'] = df['pnl'].cumsum()
        
        fig = go.Figure()
        
        # Add cumulative P&L line
        fig.add_trace(
            go.Scatter(
                x=df['exit_time'],
                y=df['cumulative_pnl'],
                mode='lines+markers',
                name='Cumulative P&L',
                line=dict(color='green', width=3),
                marker=dict(size=6)
            )
        )
        
        # Add individual trade markers
        colors = ['green' if pnl > 0 else 'red' for pnl in df['pnl']]
        fig.add_trace(
            go.Scatter(
                x=df['exit_time'],
                y=df['pnl'],
                mode='markers',
                name='Individual Trades',
                marker=dict(
                    size=10,
                    color=colors,
                    opacity=0.7
                ),
                yaxis='y2'
            )
        )
        
        # Update layout
        fig.update_layout(
            title="Trading Performance",
            xaxis_title="Date",
            yaxis=dict(title="Cumulative P&L (₹)", side="left"),
            yaxis2=dict(title="Trade P&L (₹)", side="right", overlaying="y"),
            height=400,
            template="plotly_white"
        )
        
        return fig
    
    def create_signal_strength_gauge(self, strength: float) -> go.Figure:
        """Create signal strength gauge"""
        fig = go.Figure(go.Indicator(
            mode="gauge+number+delta",
            value=strength,
            domain={'x': [0, 1], 'y': [0, 1]},
            title={'text': "Signal Strength"},
            delta={'reference': 50},
            gauge={
                'axis': {'range': [None, 100]},
                'bar': {'color': "darkblue"},
                'steps': [
                    {'range': [0, 25], 'color': "lightgray"},
                    {'range': [25, 50], 'color': "gray"},
                    {'range': [50, 75], 'color': "yellow"},
                    {'range': [75, 100], 'color': "green"}
                ],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': 90
                }
            }
        ))
        
        fig.update_layout(height=300)
        return fig
    
    def create_risk_metrics_chart(self, metrics: Dict[str, float]) -> go.Figure:
        """Create risk metrics visualization"""
        categories = list(metrics.keys())
        values = list(metrics.values())
        
        fig = go.Figure(data=go.Scatterpolar(
            r=values,
            theta=categories,
            fill='toself',
            name='Risk Metrics'
        ))
        
        fig.update_layout(
            polar=dict(
                radialaxis=dict(
                    visible=True,
                    range=[0, 100]
                )),
            showlegend=False,
            title="Risk Assessment",
            height=300
        )
        
        return fig
    
    def create_performance_heatmap(self, data: pd.DataFrame) -> go.Figure:
        """Create performance heatmap by day/hour"""
        if data.empty:
            return self._create_empty_chart("Performance Heatmap")
        
        # Extract hour and day from timestamp
        data['hour'] = pd.to_datetime(data['exit_time']).dt.hour
        data['day'] = pd.to_datetime(data['exit_time']).dt.day_name()
        
        # Create pivot table
        heatmap_data = data.pivot_table(
            values='pnl', 
            index='day', 
            columns='hour', 
            aggfunc='mean',
            fill_value=0
        )
        
        fig = go.Figure(data=go.Heatmap(
            z=heatmap_data.values,
            x=heatmap_data.columns,
            y=heatmap_data.index,
            colorscale='RdYlGn',
            text=heatmap_data.values,
            texttemplate="%{text:.0f}",
            textfont={"size": 10},
        ))
        
        fig.update_layout(
            title="P&L by Day and Hour",
            xaxis_title="Hour",
            yaxis_title="Day of Week",
            height=300
        )
        
        return fig
    
    def _create_empty_chart(self, title: str) -> go.Figure:
        """Create empty chart placeholder"""
        fig = go.Figure()
        fig.add_annotation(
            text="No data available",
            xref="paper", yref="paper",
            x=0.5, y=0.5,
            showarrow=False,
            font=dict(size=16, color="gray")
        )
        fig.update_layout(
            title=title,
            height=400,
            template="plotly_white"
        )
        return fig
    
    def format_trade_table(self, trades: List[Dict[str, Any]]) -> pd.DataFrame:
        """Format trades for table display"""
        if not trades:
            return pd.DataFrame()
        
        df = pd.DataFrame(trades)
        
        # Format columns
        if 'entry_time' in df.columns:
            df['Entry Time'] = pd.to_datetime(df['entry_time']).dt.strftime('%d-%m-%Y %H:%M')
        if 'exit_time' in df.columns:
            df['Exit Time'] = pd.to_datetime(df['exit_time']).dt.strftime('%d-%m-%Y %H:%M')
        if 'entry_price' in df.columns:
            df['Entry Price'] = df['entry_price'].apply(lambda x: f"₹{x:.2f}")
        if 'exit_price' in df.columns:
            df['Exit Price'] = df['exit_price'].apply(lambda x: f"₹{x:.2f}")
        if 'pnl' in df.columns:
            df['P&L'] = df['pnl'].apply(lambda x: f"₹{x:.2f}")
        if 'quantity' in df.columns:
            df['Quantity'] = df['quantity']
        if 'strategy' in df.columns:
            df['Strategy'] = df['strategy']
        
        # Select and order columns
        display_columns = ['Entry Time', 'Exit Time', 'Entry Price', 'Exit Price', 
                          'Quantity', 'P&L', 'Strategy']
        available_columns = [col for col in display_columns if col in df.columns]
        
        return df[available_columns]
    
    def calculate_performance_metrics(self, trades: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calculate comprehensive performance metrics"""
        if not trades:
            return self._get_empty_metrics()
        
        df = pd.DataFrame(trades)
        
        # Basic metrics
        total_trades = len(df)
        winning_trades = len(df[df['pnl'] > 0])
        losing_trades = len(df[df['pnl'] <= 0])
        win_rate = (winning_trades / total_trades * 100) if total_trades > 0 else 0
        
        # P&L metrics
        total_pnl = df['pnl'].sum()
        avg_profit = df[df['pnl'] > 0]['pnl'].mean() if winning_trades > 0 else 0
        avg_loss = df[df['pnl'] <= 0]['pnl'].mean() if losing_trades > 0 else 0
        
        # Risk metrics
        profit_factor = abs(avg_profit / avg_loss) if avg_loss != 0 else 0
        
        # Drawdown calculation
        cumulative_pnl = df['pnl'].cumsum()
        running_max = cumulative_pnl.expanding().max()
        drawdown = cumulative_pnl - running_max
        max_drawdown = drawdown.min()
        
        return {
            'total_trades': total_trades,
            'winning_trades': winning_trades,
            'losing_trades': losing_trades,
            'win_rate': win_rate,
            'total_pnl': total_pnl,
            'avg_profit': avg_profit,
            'avg_loss': avg_loss,
            'profit_factor': profit_factor,
            'max_drawdown': max_drawdown,
            'best_trade': df['pnl'].max() if total_trades > 0 else 0,
            'worst_trade': df['pnl'].min() if total_trades > 0 else 0
        }
    
    def _get_empty_metrics(self) -> Dict[str, Any]:
        """Return empty metrics structure"""
        return {
            'total_trades': 0,
            'winning_trades': 0,
            'losing_trades': 0,
            'win_rate': 0.0,
            'total_pnl': 0.0,
            'avg_profit': 0.0,
            'avg_loss': 0.0,
            'profit_factor': 0.0,
            'max_drawdown': 0.0,
            'best_trade': 0.0,
            'worst_trade': 0.0
        }
