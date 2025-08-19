from dataclasses import dataclass
import numpy as np
from typing import List, Optional
from src.agents.market_data.agent import MarketContext
from src.utils.ta import calculate_ema, calculate_psar

@dataclass
class TechnicalSignals:
    ema_9: float
    ema_20: float
    psar: float
    is_bullish_ema_cross: bool
    is_above_psar: bool
    trend_strength: float

@dataclass
class SetupSignal:
    is_valid: bool
    entry_price: float
    stop_loss: float
    target: float
    timeframe: str
    signal_type: str
    confidence: float

class SignalAnalysisAgent:
    def __init__(self):
        self.min_trend_strength = 0.6
        self.lookback_periods = {
            "1m": 100,
            "5m": 50,
            "15m": 30
        }

    async def analyze(self, market_data: MarketContext, historical_candles: dict) -> Optional[SetupSignal]:
        """Analyze market data and generate trading signals"""
        # Calculate technical indicators for multiple timeframes
        signals = {}
        for tf in ["1m", "5m", "15m"]:
            if tf in historical_candles:
                signals[tf] = self._calculate_indicators(historical_candles[tf])

        # Check for valid setup across timeframes
        setup = self._validate_setup(market_data, signals)
        return setup

    def _calculate_indicators(self, candles: List[dict]) -> TechnicalSignals:
        """Calculate technical indicators for a single timeframe"""
        closes = np.array([c["close"] for c in candles])
        
        ema_9 = calculate_ema(closes, 9)[-1]
        ema_20 = calculate_ema(closes, 20)[-1]
        psar = calculate_psar(
            highs=np.array([c["high"] for c in candles]),
            lows=np.array([c["low"] for c in candles])
        )[-1]

        is_bullish_cross = (
            ema_9 > ema_20 and
            calculate_ema(closes, 9)[-2] <= calculate_ema(closes, 20)[-2]
        )
        
        is_above_psar = closes[-1] > psar
        
        # Calculate trend strength using EMAs
        trend_strength = abs(ema_9 - ema_20) / ((ema_9 + ema_20) / 2)

        return TechnicalSignals(
            ema_9=ema_9,
            ema_20=ema_20,
            psar=psar,
            is_bullish_ema_cross=is_bullish_cross,
            is_above_psar=is_above_psar,
            trend_strength=trend_strength
        )

    def _validate_setup(
        self, 
        market_data: MarketContext, 
        signals: dict
    ) -> Optional[SetupSignal]:
        """Validate if current setup matches trading rules"""
        # Check primary timeframe (5m)
        if "5m" not in signals:
            return None
            
        primary = signals["5m"]
        if not (
            primary.is_bullish_ema_cross and
            primary.is_above_psar and
            primary.trend_strength >= self.min_trend_strength
        ):
            return None

        # Confirm with higher timeframe (15m)
        if "15m" in signals:
            htf = signals["15m"]
            if not (htf.ema_9 > htf.ema_20):  # Trend alignment
                return None

        # Entry parameters
        entry = market_data.index_price
        atr = self._calculate_atr(signals["5m"])
        stop_loss = entry - (2 * atr)  # 2 ATR stop
        target = entry + (4 * atr)     # 1:2 RR

        return SetupSignal(
            is_valid=True,
            entry_price=entry,
            stop_loss=stop_loss,
            target=target,
            timeframe="5m",
            signal_type="LONG" if primary.is_bullish_ema_cross else "SHORT",
            confidence=min(primary.trend_strength, 0.95)
        )

    def _calculate_atr(self, signals: TechnicalSignals, periods: int = 14) -> float:
        """Calculate Average True Range"""
        # Implementation depends on your data structure
        return 15.0  # Placeholder ATR value for NIFTY
