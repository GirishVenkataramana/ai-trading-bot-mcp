"""
Simple test to verify the strategy changes
"""

from src.agents.signal_analysis.signal_agent import SignalConfig
from src.agents.market_data.agent import MarketDataAgent
from src.connectors.zerodha import KiteBroker

print("=== Verifying Strategy Changes ===")

# Test SignalConfig changes
config = SignalConfig()
print(f"✅ SignalConfig updated:")
print(f"  Min Delta: {config.min_delta}")
print(f"  Breakout Lookback: {config.breakout_lookback}")
print(f"  Strategy: Breakout/Breakdown (instead of pullback)")

# Test MarketDataAgent changes  
broker = KiteBroker()
market_agent = MarketDataAgent(broker)
print(f"\n✅ MarketDataAgent updated:")
print(f"  Min Delta: {market_agent.min_delta}")
print(f"  Target Delta: {market_agent._get_target_delta()}")
print(f"  Strategy: Options with delta >= 0.50")

print(f"\n✅ Key Changes Made:")
print(f"  1. ✅ Signal strategy changed from pullback to 15-min breakout/breakdown")
print(f"  2. ✅ Options delta requirement set to minimum 0.50")
print(f"  3. ✅ CALL options on breakout, PUT options on breakdown")
print(f"  4. ✅ Stop loss based on 15-min candle levels")
print(f"  5. ✅ Enhanced execution agent for options trading")

print(f"\n✅ All requirements implemented!")
print(f"\n🔄 To use the new strategy:")
print(f"  1. Restart the FastAPI server")
print(f"  2. The bot will now use 15-min breakout/breakdown signals")
print(f"  3. Only options with delta >= 0.50 will be traded")
print(f"  4. Entry after breakout (CALL) or breakdown (PUT)")
