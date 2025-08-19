from src.utils.ta import ema

class TrendAgent:
    def __init__(self, state):
        self.state = state

    async def tick(self):
        # Need at least 20 candles on 5m
        if len(self.state.candles_5m) < 20:
            return
        closes = [c.close for c in self.state.candles_5m]
        ema9 = ema(closes, 9)
        ema20 = ema(closes, 20)
        trend = "SIDEWAYS"
        if ema9[-1] > ema20[-1] and ema20[-1] > ema20[-2]:
            trend = "BULL"
        elif ema9[-1] < ema20[-1] and ema20[-1] < ema20[-2]:
            trend = "BEAR"
        self.state.trend_bias = trend
