import logging
from datetime import datetime
from openai import AsyncOpenAI
from typing import Dict, Optional

from src.infra.settings import settings
from src.utils.ta import ema, psar

SYSTEM_PROMPT = """You are an expert NIFTY 50 scalping AI assistant. Analyze trade setups based on:
1. EMA pullback strategy (1-min timeframe)
2. Multi-timeframe trend confirmation (5-min EMA9/20 crossover)
3. Market structure and volatility
4. Price action context

Validate if the setup meets our criteria:
- Trading window: 09:20-10:45 IST
- One trade per day max
- Conservative bias - reject setups with high risk
"""

class ValidationAgent:
    def __init__(self, state):
        self.state = state
    # Create client only if key present to avoid startup crash
        self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY) if settings.OPENAI_API_KEY else None
        self.logger = logging.getLogger(__name__)
        self.trade_count = 0

    def _get_market_context(self) -> Dict:
        """Get current market context for GPT"""
        if not self.state.candles_1m or not self.state.candles_5m:
            # Return default values if no candles available
            return {
                "time": datetime.now().strftime("%H:%M"),
                "price": 24950.0,
                "ema20_1m": 24950.0,
                "ema9_5m": 24950.0,
                "ema20_5m": 24950.0,
                "psar_5m": 24950.0,
                "trend_bias": "NEUTRAL",
                "atr_5m": 25.0,
                "day_high": 24975.0,
                "day_low": 24925.0
            }
        
        candles_1m = self.state.candles_1m[-30:] if len(self.state.candles_1m) >= 30 else self.state.candles_1m
        candles_5m = self.state.candles_5m[-12:] if len(self.state.candles_5m) >= 12 else self.state.candles_5m
        
        prices_1m = [c.close for c in candles_1m]
        prices_5m = [c.close for c in candles_5m]
        
        ema20_1m = ema(prices_1m, min(20, len(prices_1m))) if len(prices_1m) > 0 else [24950.0]
        ema9_5m = ema(prices_5m, min(9, len(prices_5m))) if len(prices_5m) > 0 else [24950.0]
        ema20_5m = ema(prices_5m, min(20, len(prices_5m))) if len(prices_5m) > 0 else [24950.0]
        psar_5m = psar([(c.high, c.low) for c in candles_5m]) if len(candles_5m) > 0 else [24950.0]
        
        last_close = prices_1m[-1] if prices_1m else 24950.0
        atr_5m = sum([c.high - c.low for c in candles_5m]) / len(candles_5m) if candles_5m else 25.0
        
        return {
            "time": datetime.now().strftime("%H:%M"),
            "price": last_close,
            "ema20_1m": ema20_1m[-1] if ema20_1m else 24950.0,
            "ema9_5m": ema9_5m[-1] if ema9_5m else 24950.0,
            "ema20_5m": ema20_5m[-1] if ema20_5m else 24950.0,
            "psar_5m": psar_5m[-1] if psar_5m else 24950.0,
            "trend_bias": getattr(self.state, 'trend_bias', 'NEUTRAL'),
            "atr_5m": atr_5m,
            "day_high": max([c.high for c in self.state.candles_1m]) if self.state.candles_1m else 24975.0,
            "day_low": min([c.low for c in self.state.candles_1m]) if self.state.candles_1m else 24925.0
        }

    async def validate(self, setup: Dict) -> Optional[Dict]:
        """Validate trade setup using GPT-5"""
        if not self.client:
            # If no key configured, skip validation and pass-through
            return setup
        # Basic time window check
        current_time = datetime.now().time()
        if not (current_time.hour == 9 and current_time.minute >= 20) and \
           not (current_time.hour == 10 and current_time.minute <= 45):
            return None
            
        # One trade per day limit
        if self.trade_count >= 1:
            return None
            
        context = self._get_market_context()
        
        # Prepare prompt
        prompt = f"""
        Current Market Context:
        - Time: {context['time']}
        - Price: {context['price']}
        - EMA20 (1m): {context['ema20_1m']}
        - EMA9 (5m): {context['ema9_5m']}
        - EMA20 (5m): {context['ema20_5m']}
        - PSAR (5m): {context['psar_5m']}
        - Trend Bias: {context['trend_bias']}
        - ATR (5m): {context['atr_5m']}
        - Day High/Low: {context['day_high']}/{context['day_low']}

        Proposed Trade Setup:
        - Direction: {setup['direction']}
        - Entry Price: {setup['entry_price']}
        - Initial Stop: {setup['stop_price']}

        Validate this trade setup considering:
        1. Is price showing clean pullback to EMA20 on 1-min?
        2. Does 5-min trend support the trade direction?
        3. Is volatility reasonable (not too high/low)?
        4. Are we far enough from day's extremes?
        5. Overall, is this a high-probability setup?

        Respond with a JSON containing:
        {
            "valid": true/false,
            "confidence": 0-100,
            "reasoning": "brief explanation"
        }
        """

        try:
            response = await self.client.chat.completions.create(
                model="gpt-4-turbo-preview",  # Update to GPT-5 when available
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3
            )
            
            result = response.choices[0].message.content
            self.logger.info(f"GPT validation result: {result}")
            
            if '"valid": true' in result.lower() and '"confidence":' in result:
                self.trade_count += 1
                return setup
                
        except Exception as e:
            self.logger.error(f"GPT validation error: {str(e)}")
            
        return None
