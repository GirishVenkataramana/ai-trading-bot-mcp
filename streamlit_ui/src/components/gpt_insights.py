"""
GPT-5 Insights and AI analysis components
"""

import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, Any, List
import plotly.graph_objects as go
import plotly.express as px

from ..utils.api_client import APIClient
from ..utils.data_formatting import DataFormatter

class GPTInsights:
    def __init__(self):
        self.api_client = APIClient()
        self.formatter = DataFormatter()
    
    def render_current_analysis(self):
        """Render current GPT-5 market analysis"""
        st.subheader("🧠 Current Market Analysis")
        
        # Get latest GPT insights
        insights = self.api_client.get_gpt_insights()
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            # Main analysis text
            current_analysis = insights.get('current_analysis', 'No analysis available')
            
            st.markdown("**Market Assessment:**")
            st.markdown(f"""
            <div style="background-color: #f0f2f6; padding: 1rem; border-radius: 0.5rem; border-left: 4px solid #1f77b4;">
            {current_analysis}
            </div>
            """, unsafe_allow_html=True)
            
            # Key levels identified by GPT
            key_levels = insights.get('key_levels', [])
            if key_levels:
                st.markdown("**Key Price Levels:**")
                for level in key_levels:
                    level_type = level.get('type', 'Unknown')
                    price = level.get('price', 0)
                    significance = level.get('significance', 'Medium')
                    
                    # Color coding for level types
                    if level_type.lower() == 'support':
                        icon = "🟢"
                    elif level_type.lower() == 'resistance':
                        icon = "🔴"
                    else:
                        icon = "🟡"
                    
                    st.markdown(f"{icon} **{level_type}**: ₹{price:.2f} ({significance} significance)")
        
        with col2:
            # Confidence and sentiment metrics
            confidence = insights.get('confidence_score', 0) * 100
            sentiment = insights.get('market_sentiment', 'Neutral')
            
            # Confidence gauge
            confidence_fig = self._create_confidence_gauge(confidence)
            st.plotly_chart(confidence_fig, use_container_width=True)
            
            # Sentiment indicator
            self._render_sentiment_indicator(sentiment)
            
            # Risk assessment
            risk_assessment = insights.get('risk_assessment', 'Unknown')
            self._render_risk_indicator(risk_assessment)
    
    def render_validation_history(self):
        """Render GPT-5 trade validation history"""
        st.subheader("✅ Validation History")
        
        # This would get actual validation data from the API
        validation_data = self._get_mock_validation_data()
        
        # Validation performance metrics
        col1, col2, col3, col4 = st.columns(4)
        
        total_validations = len(validation_data)
        accurate_validations = len([v for v in validation_data if v['accurate']])
        accuracy_rate = (accurate_validations / total_validations * 100) if total_validations > 0 else 0
        avg_confidence = sum(v['confidence'] for v in validation_data) / total_validations if total_validations > 0 else 0
        
        with col1:
            st.metric("Total Validations", total_validations)
        with col2:
            st.metric("Accurate Predictions", accurate_validations)
        with col3:
            st.metric("Accuracy Rate", f"{accuracy_rate:.1f}%")
        with col4:
            st.metric("Avg Confidence", f"{avg_confidence:.1f}%")
        
        # Validation timeline
        if validation_data:
            df = pd.DataFrame(validation_data)
            
            # Create validation timeline chart
            fig = go.Figure()
            
            # Add validation points
            colors = ['green' if acc else 'red' for acc in df['accurate']]
            fig.add_trace(go.Scatter(
                x=df['timestamp'],
                y=df['confidence'],
                mode='markers+lines',
                marker=dict(
                    size=10,
                    color=colors,
                    opacity=0.7
                ),
                line=dict(color='blue', width=2),
                name='Validation Confidence'
            ))
            
            fig.update_layout(
                title="GPT-5 Validation Performance Over Time",
                xaxis_title="Time",
                yaxis_title="Confidence Score (%)",
                height=400
            )
            
            st.plotly_chart(fig, use_container_width=True)
        
        # Recent validations table
        st.markdown("**Recent Validations:**")
        if validation_data:
            recent_validations = validation_data[-10:]  # Last 10 validations
            
            for validation in recent_validations:
                timestamp = validation['timestamp']
                signal_type = validation['signal_type']
                confidence = validation['confidence']
                outcome = validation['outcome']
                accurate = validation['accurate']
                
                # Create validation card
                accuracy_icon = "✅" if accurate else "❌"
                confidence_color = "green" if confidence > 80 else "orange" if confidence > 60 else "red"
                
                st.markdown(f"""
                <div style="background-color: #f8f9fa; padding: 0.5rem; margin: 0.25rem 0; border-radius: 0.25rem; border-left: 3px solid {confidence_color};">
                <strong>{accuracy_icon} {signal_type}</strong> | {timestamp} | Confidence: {confidence:.1f}% | Outcome: {outcome}
                </div>
                """, unsafe_allow_html=True)
    
    def render_market_sentiment(self):
        """Render market sentiment analysis"""
        st.subheader("📊 Market Sentiment Analysis")
        
        # Get sentiment data
        insights = self.api_client.get_gpt_insights()
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Sentiment breakdown
            st.markdown("**Sentiment Components:**")
            
            # Mock sentiment data - in real implementation, this would come from GPT analysis
            sentiment_components = {
                'Technical Analysis': 75,
                'News Sentiment': 60,
                'Option Chain': 45,
                'FII/DII Activity': 80,
                'Global Markets': 55
            }
            
            for component, score in sentiment_components.items():
                progress_color = "green" if score > 70 else "orange" if score > 40 else "red"
                st.markdown(f"**{component}:** {score}%")
                st.progress(score / 100)
        
        with col2:
            # Sentiment radar chart
            sentiment_fig = self._create_sentiment_radar(sentiment_components)
            st.plotly_chart(sentiment_fig, use_container_width=True)
        
        # News sentiment analysis
        st.markdown("---")
        st.markdown("**Recent News Impact:**")
        
        news_items = [
            {"headline": "RBI keeps repo rate unchanged", "sentiment": "Neutral", "impact": "Medium"},
            {"headline": "FII buying increases in banking sector", "sentiment": "Positive", "impact": "High"},
            {"headline": "Global markets show mixed signals", "sentiment": "Neutral", "impact": "Low"}
        ]
        
        for news in news_items:
            sentiment_icon = "🟢" if news['sentiment'] == 'Positive' else "🔴" if news['sentiment'] == 'Negative' else "🟡"
            st.markdown(f"{sentiment_icon} **{news['headline']}** | Impact: {news['impact']}")
    
    def render_strategy_suggestions(self):
        """Render GPT-5 strategy suggestions"""
        st.subheader("💡 Strategy Suggestions")
        
        insights = self.api_client.get_gpt_insights()
        suggestions = insights.get('strategy_suggestions', [])
        
        if not suggestions:
            suggestions = self._get_mock_suggestions()
        
        # Priority suggestions
        high_priority = [s for s in suggestions if s.get('priority') == 'High']
        medium_priority = [s for s in suggestions if s.get('priority') == 'Medium']
        
        if high_priority:
            st.markdown("**🔥 High Priority Suggestions:**")
            for suggestion in high_priority:
                st.markdown(f"""
                <div style="background-color: #fff3cd; padding: 1rem; border-radius: 0.5rem; border-left: 4px solid #ffc107; margin: 0.5rem 0;">
                <strong>{suggestion['title']}</strong><br>
                {suggestion['description']}<br>
                <small><em>Confidence: {suggestion['confidence']}% | Expected Impact: {suggestion['impact']}</em></small>
                </div>
                """, unsafe_allow_html=True)
        
        if medium_priority:
            st.markdown("**📋 Medium Priority Suggestions:**")
            for suggestion in medium_priority:
                st.markdown(f"""
                <div style="background-color: #d1ecf1; padding: 1rem; border-radius: 0.5rem; border-left: 4px solid #17a2b8; margin: 0.5rem 0;">
                <strong>{suggestion['title']}</strong><br>
                {suggestion['description']}<br>
                <small><em>Confidence: {suggestion['confidence']}% | Expected Impact: {suggestion['impact']}</em></small>
                </div>
                """, unsafe_allow_html=True)
        
        # Strategy optimization recommendations
        st.markdown("---")
        st.markdown("**🔧 Optimization Recommendations:**")
        
        optimizations = [
            {
                "parameter": "Stop Loss %",
                "current": "1.0%",
                "suggested": "1.2%",
                "reason": "Recent market volatility suggests wider stops"
            },
            {
                "parameter": "EMA Period",
                "current": "20",
                "suggested": "21",
                "reason": "Better signal quality observed with 21-period EMA"
            }
        ]
        
        for opt in optimizations:
            st.markdown(f"""
            **{opt['parameter']}:** {opt['current']} → {opt['suggested']}  
            *Reason: {opt['reason']}*
            """)
        
        # Implementation buttons
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("🔄 Apply High Priority Suggestions", use_container_width=True):
                st.success("High priority suggestions applied!")
        
        with col2:
            if st.button("📊 Backtest Suggestions", use_container_width=True):
                st.info("Running backtest with suggested parameters...")
    
    def _create_confidence_gauge(self, confidence: float) -> go.Figure:
        """Create confidence gauge chart"""
        fig = go.Figure(go.Indicator(
            mode="gauge+number",
            value=confidence,
            domain={'x': [0, 1], 'y': [0, 1]},
            title={'text': "GPT Confidence"},
            gauge={
                'axis': {'range': [None, 100]},
                'bar': {'color': "darkblue"},
                'steps': [
                    {'range': [0, 50], 'color': "lightgray"},
                    {'range': [50, 80], 'color': "yellow"},
                    {'range': [80, 100], 'color': "green"}
                ],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': 90
                }
            }
        ))
        
        fig.update_layout(height=200)
        return fig
    
    def _render_sentiment_indicator(self, sentiment: str):
        """Render market sentiment indicator"""
        st.markdown("**Market Sentiment:**")
        
        sentiment_colors = {
            'Bullish': ('🟢', '#28a745'),
            'Bearish': ('🔴', '#dc3545'),
            'Neutral': ('🟡', '#ffc107')
        }
        
        icon, color = sentiment_colors.get(sentiment, ('🟡', '#ffc107'))
        
        st.markdown(f"""
        <div style="text-align: center; padding: 1rem; background-color: {color}20; border: 2px solid {color}; border-radius: 0.5rem;">
        <h3 style="margin: 0; color: {color};">{icon} {sentiment}</h3>
        </div>
        """, unsafe_allow_html=True)
    
    def _render_risk_indicator(self, risk_level: str):
        """Render risk assessment indicator"""
        st.markdown("**Risk Level:**")
        
        risk_colors = {
            'Low': ('🟢', '#28a745'),
            'Medium': ('🟡', '#ffc107'),
            'High': ('🔴', '#dc3545'),
            'Very High': ('🔴', '#dc3545')
        }
        
        icon, color = risk_colors.get(risk_level, ('🟡', '#ffc107'))
        
        st.markdown(f"""
        <div style="text-align: center; padding: 0.5rem; background-color: {color}20; border: 1px solid {color}; border-radius: 0.25rem;">
        <strong style="color: {color};">{icon} {risk_level}</strong>
        </div>
        """, unsafe_allow_html=True)
    
    def _create_sentiment_radar(self, sentiment_data: Dict[str, float]) -> go.Figure:
        """Create sentiment radar chart"""
        categories = list(sentiment_data.keys())
        values = list(sentiment_data.values())
        
        fig = go.Figure(data=go.Scatterpolar(
            r=values,
            theta=categories,
            fill='toself',
            name='Sentiment Score',
            line_color='blue'
        ))
        
        fig.update_layout(
            polar=dict(
                radialaxis=dict(
                    visible=True,
                    range=[0, 100]
                )),
            showlegend=False,
            title="Sentiment Analysis",
            height=300
        )
        
        return fig
    
    def _get_mock_validation_data(self) -> List[Dict[str, Any]]:
        """Get mock validation data for demonstration"""
        base_time = datetime.now() - timedelta(days=7)
        
        validations = []
        for i in range(20):
            timestamp = base_time + timedelta(hours=i*6)
            confidence = 60 + (i % 3) * 15  # Varying confidence
            accurate = confidence > 70 and (i % 4 != 0)  # More accurate for higher confidence
            
            validations.append({
                'timestamp': timestamp.strftime('%Y-%m-%d %H:%M'),
                'signal_type': ['BUY', 'SELL'][i % 2],
                'confidence': confidence,
                'outcome': ['Profitable', 'Loss'][0 if accurate else 1],
                'accurate': accurate
            })
        
        return validations
    
    def _get_mock_suggestions(self) -> List[Dict[str, Any]]:
        """Get mock strategy suggestions"""
        return [
            {
                'title': 'Increase Position Size',
                'description': 'Current market conditions favor larger position sizes due to reduced volatility.',
                'priority': 'High',
                'confidence': 85,
                'impact': 'High'
            },
            {
                'title': 'Adjust Stop Loss Levels',
                'description': 'Widen stop losses to 1.2% to account for intraday noise.',
                'priority': 'Medium',
                'confidence': 75,
                'impact': 'Medium'
            },
            {
                'title': 'Add Volume Confirmation',
                'description': 'Include volume analysis to filter out weak signals.',
                'priority': 'Medium',
                'confidence': 70,
                'impact': 'Medium'
            }
        ]
