from dataclasses import dataclass
from typing import List, Dict
from datetime import datetime
from src.connectors.zerodha import KiteBroker

@dataclass
class OptionChainData:
    strike: float
    delta: float
    iv: float
    ltp: float
    volume: int

@dataclass
class MarketContext:
    index_price: float
    spot_price: float
    options: List[OptionChainData]
    timestamp: datetime

class MarketDataAgent:
    def __init__(self, broker: KiteBroker):
        self.broker = broker
        self.index_token = 256265  # NIFTY 50
        self.min_delta = 0.50  # Minimum delta requirement
        self.delta_ranges = {
            "MON": 0.5,  # 50 delta minimum
            "TUE": 0.5,  # 50 delta minimum  
            "WED": 0.5,  # 50 delta minimum
            "THU": 0.0,  # No trading
            "FRI": 0.5,  # 50 delta minimum
        }

    async def get_market_data(self) -> MarketContext:
        """Fetch live market data from Zerodha"""
        index_quote = await self.broker.get_quote([self.index_token])
        index_price = index_quote[str(self.index_token)]["last_price"]
        
        # Get option chain for current expiry
        options = await self.broker.get_option_chain("NIFTY")
        
        # Filter options based on daily delta strategy
        target_delta = self._get_target_delta()
        filtered_options = self._filter_options_by_delta(options, target_delta)
        
        return MarketContext(
            index_price=index_price,
            spot_price=index_price,  # For NIFTY, index is spot
            options=filtered_options,
            timestamp=datetime.now()
        )

    def _get_target_delta(self) -> float:
        """Get target delta based on day of week - minimum 0.50"""
        day = datetime.now().strftime("%a").upper()
        return max(self.delta_ranges.get(day, 0.0), self.min_delta)

    def _filter_options_by_delta(
        self, options: Dict, target_delta: float
    ) -> List[OptionChainData]:
        """Filter options based on target delta - minimum 0.50"""
        filtered = []
        tolerance = 0.05  # ±5% from target delta
        
        for option in options:
            # Enforce minimum delta of 0.50
            if option["delta"] >= self.min_delta and abs(option["delta"] - target_delta) <= tolerance:
                filtered.append(
                    OptionChainData(
                        strike=option.get("strike_price", option.get("strike", 0)),
                        delta=option["delta"],
                        iv=option.get("implied_volatility", 0),
                        ltp=option.get("last_price", 0),
                        volume=option.get("volume", 0)
                    )
                )
        
        return sorted(filtered, key=lambda x: abs(x.delta - target_delta))[:3]
    
    async def get_options_for_signal(self, signal_type: str, spot_price: float) -> List[OptionChainData]:
        """Get suitable options based on signal type and delta requirements"""
        try:
            # Get option chain
            options = await self.broker.get_option_chain("NIFTY")
            
            # Filter for appropriate strikes based on signal type
            if signal_type == "CALL":
                # For CALL, look for strikes near or slightly OTM
                suitable_options = [opt for opt in options 
                                  if opt.get("option_type") == "CE" 
                                  and opt.get("strike", 0) >= spot_price - 100
                                  and opt.get("strike", 0) <= spot_price + 200
                                  and opt.get("delta", 0) >= self.min_delta]
            elif signal_type == "PUT":
                # For PUT, look for strikes near or slightly OTM  
                suitable_options = [opt for opt in options
                                  if opt.get("option_type") == "PE"
                                  and opt.get("strike", 0) <= spot_price + 100
                                  and opt.get("strike", 0) >= spot_price - 200
                                  and opt.get("delta", 0) >= self.min_delta]
            else:
                return []
            
            # Convert to OptionChainData and sort by delta
            result = []
            for opt in suitable_options:
                result.append(OptionChainData(
                    strike=opt.get("strike", 0),
                    delta=opt.get("delta", 0),
                    iv=opt.get("iv", 0),
                    ltp=opt.get("ltp", 0),
                    volume=opt.get("volume", 0)
                ))
            
            # Return top 3 options with highest delta (above 0.50)
            return sorted(result, key=lambda x: x.delta, reverse=True)[:3]
            
        except Exception as e:
            print(f"Error getting options for signal: {e}")
            return []
