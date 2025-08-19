import logging
from typing import Dict, Optional
from dataclasses import dataclass
from src.utils.ta import ema, psar, atr

@dataclass
class SignalConfig:
    ema_length: int = 20
    atr_length: int = 14
    breakout_lookback: int = 3  # Number of 15-min candles to check for breakout
    min_trend_strength: float = 0.6  # Minimum % of candles showing trend
    min_delta: float = 0.50  # Minimum delta for options trading

class SignalAgent:
    def __init__(self, state):
        self.state = state
        self.config = SignalConfig()
        self.logger = logging.getLogger(__name__)
        
    def _calculate_indicators(self) -> Dict:
        """Calculate technical indicators"""
        if len(self.state.candles_1m) < max(self.config.ema_length, self.config.atr_length):
            return {}
            
        prices = [c.close for c in self.state.candles_1m]
        highs = [c.high for c in self.state.candles_1m]
        lows = [c.low for c in self.state.candles_1m]
        
        ema20 = ema(prices, self.config.ema_length)
        atr_val = atr(highs, lows, prices, self.config.atr_length)
        psar_vals = psar(list(zip(highs, lows)))
        
        return {
            "ema20": ema20[-1],
            "atr": atr_val[-1],
            "psar": psar_vals[-1],
            "prev_ema": ema20[-2],
            "price": prices[-1],
            "high": highs[-1],
            "low": lows[-1]
        }
        
    def _check_breakout_breakdown(self, ind: Dict) -> Optional[str]:
        """Check for valid breakout/breakdown setup on 15-min candles"""
        if not ind or len(self.state.candles_15m) < self.config.breakout_lookback + 1:
            return None
            
        current_candle = self.state.candles_15m[-1]
        recent_candles = self.state.candles_15m[-self.config.breakout_lookback-1:-1]  # Exclude current candle
        
        # Get the high and low of recent candles
        recent_high = max(c.high for c in recent_candles)
        recent_low = min(c.low for c in recent_candles)
        
        # Check for breakout (CALL entry)
        if current_candle.close > recent_high:
            self.logger.info(f"Breakout detected: Close {current_candle.close} > Recent High {recent_high}")
            # Confirm trend alignment
            if self.state.trend_bias in ["BULL", "NEUTRAL"]:
                return "CALL"
                
        # Check for breakdown (PUT entry)  
        elif current_candle.close < recent_low:
            self.logger.info(f"Breakdown detected: Close {current_candle.close} < Recent Low {recent_low}")
            # Confirm trend alignment
            if self.state.trend_bias in ["BEAR", "NEUTRAL"]:
                return "PUT"
                
        return None
        
    def _calculate_stops(self, direction: str, ind: Dict) -> Dict[str, float]:
        """Calculate stop loss levels for options trading"""
        if direction == "CALL":
            # For CALL options, use recent swing low or 15-min candle low
            if len(self.state.candles_15m) >= 2:
                stop_price = min(c.low for c in self.state.candles_15m[-2:])
            else:
                # Fallback to 1-min data
                swing_low = min(c.low for c in self.state.candles_1m[-5:])
                atr_stop = ind["price"] - (2 * ind["atr"])
                stop_price = max(swing_low, atr_stop)
            
        else:  # PUT
            # For PUT options, use recent swing high or 15-min candle high
            if len(self.state.candles_15m) >= 2:
                stop_price = max(c.high for c in self.state.candles_15m[-2:])
            else:
                # Fallback to 1-min data
                swing_high = max(c.high for c in self.state.candles_1m[-5:])
                atr_stop = ind["price"] + (2 * ind["atr"])
                stop_price = min(swing_high, atr_stop)
            
        return {
            "stop_price": stop_price,
            "atr": ind["atr"]
        }
        
    async def tick(self) -> Optional[Dict]:
        """Process latest market data and generate signals"""
        try:
            # Calculate indicators
            ind = self._calculate_indicators()
            if not ind:
                return None
                
            # Check for breakout/breakdown setup
            direction = self._check_breakout_breakdown(ind)
            if not direction:
                return None
                
            # Calculate stops
            stops = self._calculate_stops(direction, ind)
            
            # Generate trade candidate
            candidate = {
                "direction": direction,
                "entry_price": ind["price"],
                "stop_price": stops["stop_price"],
                "instrument_type": "OPTIONS",  # Flag for options trading
                "min_delta": self.config.min_delta,  # Delta requirement
                "strategy_signals": {
                    "setup": "BREAKOUT_BREAKDOWN",
                    "trend_bias": self.state.trend_bias,
                    "atr": stops["atr"],
                    "ema20": ind["ema20"],
                    "psar": ind["psar"],
                    "timeframe": "15m"
                }
            }
            
            self.logger.info(f"Generated signal: {candidate}")
            return candidate
            
        except Exception as e:
            self.logger.error(f"Error generating signals: {str(e)}")
            return None

    async def generate_signal(self) -> Optional[Dict]:
        """Alias for tick method for backward compatibility"""
        return await self.tick()
