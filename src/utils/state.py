import asyncio
from collections import deque

class State:
    def __init__(self):
        self.candles_1m = deque(maxlen=200)
        self.candles_5m = deque(maxlen=200)
        self.candles_15m = deque(maxlen=400)
        self.trade_taken_key = None
        self.lock = asyncio.Lock()
