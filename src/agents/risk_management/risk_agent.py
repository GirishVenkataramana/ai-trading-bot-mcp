import math
import logging
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from dataclasses import dataclass
from typing import Dict, Optional
from src.infra.redis_cache import redis_client

IST = ZoneInfo("Asia/Kolkata")

@dataclass
class RiskParameters:
    capital: float = 20000.0  # Initial capital
    risk_per_trade: float = 0.02  # 2% risk per trade
    reward_ratio: float = 2.0  # Reward:Risk ratio target
    min_stop_distance: float = 5.0  # Minimum stop distance
    lot_size: int = 50  # NIFTY lot size

class RiskAgent:
    def __init__(self, state):
        self.state = state
        self.params = RiskParameters()
        self.logger = logging.getLogger(__name__)

    async def _acquire_daily_lock(self) -> bool:
        """Use Redis to enforce one trade per day rule"""
        r = redis_client.redis
        today = datetime.now(IST).date().isoformat()
        key = f"trade_taken:{today}"
        # set if not exists with TTL till midnight IST
        now = datetime.now(IST)
        midnight = datetime.combine(now.date(), datetime.min.time(), tzinfo=IST) + timedelta(days=1)
        ttl = int((midnight - now).total_seconds())
        return await r.set(key, "1", ex=ttl, nx=True) is True

    def _calculate_position_size(self, entry_price: float, stop_price: float) -> int:
        """Calculate position size based on risk parameters"""
        risk_amount = self.params.capital * self.params.risk_per_trade
        price_risk = abs(entry_price - stop_price)
        
        if price_risk < self.params.min_stop_distance:
            self.logger.warning(f"Stop distance {price_risk} too small")
            return 0
            
        # Calculate raw position size
        position_size = risk_amount / price_risk
        
        # For options/small positions, use minimum 1 lot if affordable
        if position_size < self.params.lot_size:
            # Check if we can afford at least 1 lot
            min_cost = self.params.lot_size * price_risk
            if min_cost <= risk_amount * 2:  # Allow 2x risk for small positions
                position_size = self.params.lot_size
            else:
                self.logger.warning("Position size calculation resulted in zero quantity")
                return 0
        else:
            # Round down to nearest lot size
            position_size = (position_size // self.params.lot_size) * self.params.lot_size
        
        if position_size == 0:
            self.logger.warning("Position size calculation resulted in zero quantity")
            return 0
            
        return int(position_size)

    def _calculate_targets(self, entry_price: float, stop_price: float, direction: str) -> Dict[str, float]:
        """Calculate profit targets based on risk:reward ratio"""
        price_risk = abs(entry_price - stop_price)
        target_1 = entry_price + (price_risk * self.params.reward_ratio) if direction == "LONG" else \
                   entry_price - (price_risk * self.params.reward_ratio)
                   
        return {
            "target_1": target_1,
            "risk_amount": self.params.capital * self.params.risk_per_trade
        }

    async def size(self, candidate: Dict) -> Optional[Dict]:
        """Apply position sizing and risk management rules"""
        try:
            # Enforce one trade per day
            if not await self._acquire_daily_lock():
                self.logger.info("Daily trade already taken")
                return None
                
            # Basic validation
            if not all(k in candidate for k in ["direction", "entry_price", "stop_price"]):
                self.logger.error("Invalid setup parameters")
                return None
                
            # Calculate position size
            qty = self._calculate_position_size(candidate["entry_price"], candidate["stop_price"])
            if qty <= 0:
                return None
                
            # Calculate targets
            targets = self._calculate_targets(candidate["entry_price"], candidate["stop_price"], candidate["direction"])
            
            # Enrich setup with position sizing and targets
            plan = {
                **candidate,
                "qty": qty,
                "target_1": targets["target_1"],
                "risk_amount": targets["risk_amount"],
                "reward_ratio": self.params.reward_ratio
            }
            
            self.logger.info(f"Position sized: {plan}")
            return plan
            
        except Exception as e:
            self.logger.error(f"Error in position sizing: {str(e)}")
            return None
