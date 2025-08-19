"""
Test script for new Options Breakout/Breakdown Strategy
- Delta >= 0.50 requirement
- 15-minute breakout/breakdown entry
- CALL options on breakout, PUT options on breakdown
"""

import asyncio
import logging
from datetime import datetime
from src.agents.signal_analysis.signal_agent import SignalAgent, SignalConfig
from src.agents.market_data.agent import MarketDataAgent
from src.connectors.zerodha import KiteBroker
from src.utils.state import TradingState

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def test_breakout_strategy():
    """Test the new breakout/breakdown options strategy"""
    
    print("=== Testing Options Breakout/Breakdown Strategy ===")
    
    # Initialize components
    broker = KiteBroker()
    market_data_agent = MarketDataAgent(broker)
    
    # Create mock trading state with 15-minute candles
    mock_state = TradingState()
    mock_state.trend_bias = "BULL"
    
    # Mock 15-minute candles for breakout scenario
    from src.data.models import CandleData
    mock_state.candles_15m = [
        CandleData(ts=datetime.now(), open=24900, high=24950, low=24880, close=24920, volume=1000),
        CandleData(ts=datetime.now(), open=24920, high=24960, low=24900, close=24940, volume=1200),
        CandleData(ts=datetime.now(), open=24940, high=24970, low=24930, close=24950, volume=1100),
        CandleData(ts=datetime.now(), open=24950, high=25000, low=24945, close=24980, volume=1500),  # Breakout candle
    ]
    
    # Mock 1-minute candles for indicators
    mock_state.candles_1m = [
        CandleData(ts=datetime.now(), open=24970, high=24985, low=24970, close=24980, volume=100),
        CandleData(ts=datetime.now(), open=24980, high=24990, low=24975, close=24985, volume=120),
    ]
    
    # Initialize signal agent
    signal_agent = SignalAgent(mock_state)
    
    # Test signal generation
    print("\n=== Testing Signal Generation ===")
    signal = await signal_agent.tick()
    
    if signal:
        print(f"✅ Signal Generated:")
        print(f"  Direction: {signal['direction']}")
        print(f"  Entry Price: {signal['entry_price']}")
        print(f"  Stop Price: {signal['stop_price']}")
        print(f"  Instrument Type: {signal['instrument_type']}")
        print(f"  Min Delta Required: {signal['min_delta']}")
        print(f"  Strategy Setup: {signal['strategy_signals']['setup']}")
        print(f"  Timeframe: {signal['strategy_signals']['timeframe']}")
        
        # Test options selection
        print(f"\n=== Testing Options Selection for {signal['direction']} ===")
        try:
            suitable_options = await market_data_agent.get_options_for_signal(
                signal['direction'], 
                signal['entry_price']
            )
            
            if suitable_options:
                print(f"✅ Found {len(suitable_options)} suitable options:")
                for i, option in enumerate(suitable_options, 1):
                    print(f"  {i}. Strike: {option.strike}, Delta: {option.delta:.3f}, LTP: {option.ltp}")
            else:
                print(f"❌ No suitable options found with delta >= {signal['min_delta']}")
                
        except Exception as e:
            print(f"❌ Error testing options selection: {e}")
            
    else:
        print("❌ No signal generated")
        
    # Test configuration
    print(f"\n=== Strategy Configuration ===")
    config = SignalConfig()
    print(f"  Minimum Delta: {config.min_delta}")
    print(f"  Breakout Lookback: {config.breakout_lookback} candles")
    print(f"  EMA Length: {config.ema_length}")
    print(f"  ATR Length: {config.atr_length}")
    
    print(f"\n=== Market Data Agent Configuration ===")
    print(f"  Minimum Delta: {market_data_agent.min_delta}")
    print(f"  Current Day Target Delta: {market_data_agent._get_target_delta()}")

if __name__ == "__main__":
    asyncio.run(test_breakout_strategy())
