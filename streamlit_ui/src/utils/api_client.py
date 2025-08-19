"""
API Client for communicating with the trading bot backend
"""

import httpx
import asyncio
from typing import Dict, Any, Optional, List
import json
from datetime import datetime
import streamlit as st

class APIClient:
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.timeout = 30.0
    
    def _make_request(self, method: str, endpoint: str, **kwargs) -> Optional[Dict[str, Any]]:
        """Make HTTP request to the trading bot API"""
        try:
            with httpx.Client(timeout=self.timeout) as client:
                url = f"{self.base_url}{endpoint}"
                response = client.request(method, url, **kwargs)
                response.raise_for_status()
                return response.json()
        except httpx.RequestError as e:
            st.error(f"Connection error: {str(e)}")
            return None
        except httpx.HTTPStatusError as e:
            st.error(f"HTTP error {e.response.status_code}: {e.response.text}")
            return None
        except Exception as e:
            st.error(f"Unexpected error: {str(e)}")
            return None
    
    def start_bot(self) -> bool:
        """Start the trading bot"""
        response = self._make_request("POST", "/api/bot/start")
        return response is not None and response.get("status") == "success"
    
    def stop_bot(self) -> bool:
        """Stop the trading bot"""
        response = self._make_request("POST", "/api/bot/stop")
        return response is not None and response.get("status") == "success"
    
    def get_bot_status(self) -> Dict[str, Any]:
        """Get current bot status"""
        response = self._make_request("GET", "/api/bot/status")
        if response:
            return response
        return {"status": "unknown", "uptime": 0, "last_trade": None}
    
    def check_bot_health(self) -> bool:
        """Check if bot API is healthy"""
        response = self._make_request("GET", "/health")
        return response is not None
    
    def check_zerodha_connection(self) -> bool:
        """Check Zerodha connection status"""
        response = self._make_request("GET", "/api/zerodha/status")
        return response is not None and response.get("connected", False)
    
    def check_database_connection(self) -> bool:
        """Check database connection status"""
        response = self._make_request("GET", "/api/system/db-status")
        return response is not None and response.get("connected", False)
    
    def check_redis_connection(self) -> bool:
        """Check Redis connection status"""
        response = self._make_request("GET", "/api/system/redis-status")
        return response is not None and response.get("connected", False)
    
    def get_quick_stats(self) -> Dict[str, Any]:
        """Get quick statistics for dashboard"""
        response = self._make_request("GET", "/api/stats/quick")
        if response:
            return response
        return {
            "capital": 20000,
            "todays_pnl": 0.0,
            "trades_today": 0,
            "win_rate": 0.0,
            "avg_profit": 0.0
        }
    
    def get_portfolio_summary(self) -> Dict[str, Any]:
        """Get portfolio summary"""
        response = self._make_request("GET", "/api/portfolio/summary")
        if response:
            return response
        return {
            "total_capital": 20000,
            "available_cash": 20000,
            "invested_amount": 0,
            "current_positions": [],
            "todays_pnl": 0.0,
            "total_pnl": 0.0
        }
    
    def get_live_data(self, symbol: str = "NIFTY 50") -> Dict[str, Any]:
        """Get live market data for a symbol"""
        encoded_symbol = symbol.replace(" ", "%20")
        response = self._make_request("GET", f"/api/market/live/{encoded_symbol}")
        if response:
            return response
        return {
            "symbol": symbol,
            "price": 19000.0,
            "change": 0.0,
            "change_percent": 0.0,
            "volume": 0,
            "timestamp": "2025-01-01T00:00:00"
        }
    
    def get_ema_indicators(self) -> Dict[str, Any]:
        """Get EMA indicators (9, 20, 200) for NIFTY 50"""
        response = self._make_request("GET", "/api/indicators/ema")
        if response:
            return response
        return {
            "current_price": 24970.0,
            "ema_9": 24965.0,
            "ema_20": 24960.0,
            "ema_200": 24950.0,
            "timestamp": "2025-01-01T00:00:00",
            "trend_analysis": {
                "short_term": "Neutral",
                "medium_term": "Neutral", 
                "long_term": "Neutral"
            }
        }
    
    def get_options_chain(self) -> Dict[str, Any]:
        """Get options chain with delta 40, 50, 60 for CALL and PUT"""
        response = self._make_request("GET", "/api/options/chain")
        if response:
            return response
        return {
            "current_price": 24970.0,
            "atm_strike": 25000,
            "expiry_date": "2025-08-29",
            "calls": [
                {"strike": 24950, "delta": 0.6, "premium": 45.5, "iv": 18.2, "volume": 1200, "oi": 55000},
                {"strike": 25000, "delta": 0.5, "premium": 25.0, "iv": 16.5, "volume": 1500, "oi": 65000},
                {"strike": 25050, "delta": 0.4, "premium": 12.5, "iv": 17.8, "volume": 1000, "oi": 45000}
            ],
            "puts": [
                {"strike": 24950, "delta": 0.4, "premium": 15.0, "iv": 17.5, "volume": 900, "oi": 48000},
                {"strike": 25000, "delta": 0.5, "premium": 30.0, "iv": 16.0, "volume": 1300, "oi": 60000},
                {"strike": 25050, "delta": 0.6, "premium": 55.0, "iv": 18.0, "volume": 1100, "oi": 52000}
            ],
            "timestamp": "2025-01-01T00:00:00"
        }
        response = self._make_request("GET", f"/api/market/live/{symbol}")
        if response:
            return response
        return {
            "symbol": symbol,
            "price": 0.0,
            "change": 0.0,
            "change_percent": 0.0,
            "volume": 0,
            "timestamp": datetime.now().isoformat()
        }
    
    def get_chart_data(self, symbol: str, timeframe: str = "5minute", 
                       days: int = 1) -> List[Dict[str, Any]]:
        """Get chart data for plotting"""
        params = {"timeframe": timeframe, "days": days}
        response = self._make_request("GET", f"/api/market/chart/{symbol}", params=params)
        if response and "data" in response:
            return response["data"]
        return []
    
    def get_signals(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent trading signals"""
        params = {"limit": limit}
        response = self._make_request("GET", "/api/signals/recent", params=params)
        if response and "signals" in response:
            return response["signals"]
        return []
    
    def get_trades(self, start_date: Optional[str] = None, 
                   end_date: Optional[str] = None, limit: int = 100) -> List[Dict[str, Any]]:
        """Get trade history"""
        params = {"limit": limit}
        if start_date:
            params["start_date"] = start_date
        if end_date:
            params["end_date"] = end_date
        
        response = self._make_request("GET", "/api/trades/history", params=params)
        if response and "trades" in response:
            return response["trades"]
        return []
    
    def get_performance_metrics(self, period: str = "1M") -> Dict[str, Any]:
        """Get performance metrics"""
        params = {"period": period}
        response = self._make_request("GET", "/api/stats/performance", params=params)
        if response:
            return response
        return {
            "total_trades": 0,
            "win_rate": 0.0,
            "avg_profit": 0.0,
            "avg_loss": 0.0,
            "profit_factor": 0.0,
            "max_drawdown": 0.0,
            "sharpe_ratio": 0.0
        }
    
    def get_gpt_insights(self) -> Dict[str, Any]:
        """Get latest GPT-5 insights"""
        response = self._make_request("GET", "/api/gpt/insights")
        if response:
            return response
        return {
            "current_analysis": "No analysis available",
            "market_sentiment": "Neutral",
            "confidence_score": 0.0,
            "key_levels": [],
            "strategy_suggestions": [],
            "risk_assessment": "Unknown"
        }
    
    def update_strategy_config(self, config: Dict[str, Any]) -> bool:
        """Update strategy configuration"""
        response = self._make_request("POST", "/api/config/strategy", json=config)
        return response is not None and response.get("status") == "success"
    
    def get_strategy_config(self) -> Dict[str, Any]:
        """Get current strategy configuration"""
        response = self._make_request("GET", "/api/config/strategy")
        if response:
            return response
        return {
            "capital": 20000,
            "risk_percent": 2.0,
            "strategy_mode": "EMA Pullback",
            "timeframes": ["5m", "15m"],
            "stop_loss_percent": 1.0,
            "target_percent": 2.0,
            "max_trades_per_day": 1,
            "trading_hours": {"start": "09:20", "end": "10:45"}
        }
    
    def export_trades(self, format: str = "csv", 
                      start_date: Optional[str] = None,
                      end_date: Optional[str] = None) -> Optional[bytes]:
        """Export trade data"""
        params = {"format": format}
        if start_date:
            params["start_date"] = start_date
        if end_date:
            params["end_date"] = end_date
        
        try:
            with httpx.Client(timeout=self.timeout) as client:
                response = client.get(f"{self.base_url}/api/trades/export", params=params)
                response.raise_for_status()
                return response.content
        except Exception as e:
            st.error(f"Export failed: {str(e)}")
            return None
