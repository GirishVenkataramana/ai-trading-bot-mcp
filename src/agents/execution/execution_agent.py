import logging
from typing import Dict, Optional
from datetime import datetime
from src.connectors.zerodha import KiteBroker
from src.agents.market_data.agent import MarketDataAgent

class ExecutionAgent:
    def __init__(self, state):
        self.state = state
        self.broker = KiteBroker()
        self.market_data = MarketDataAgent(self.broker)
        self.logger = logging.getLogger(__name__)
        self._active_orders = {}

    async def _select_option_instrument(self, plan: Dict) -> Optional[Dict]:
        """Select appropriate option instrument with delta >= 0.50"""
        try:
            if plan.get("instrument_type") != "OPTIONS":
                return {"symbol": "NIFTY", "instrument_type": "INDEX"}  # Fallback to index
            
            # Get current NIFTY price
            current_price = plan["entry_price"]
            signal_type = plan["direction"]  # CALL or PUT
            
            # Get suitable options with delta >= 0.50
            suitable_options = await self.market_data.get_options_for_signal(signal_type, current_price)
            
            if not suitable_options:
                self.logger.warning(f"No suitable {signal_type} options found with delta >= 0.50")
                return None
            
            # Select the best option (highest delta)
            best_option = suitable_options[0]
            
            self.logger.info(f"Selected {signal_type} option: Strike {best_option.strike}, Delta {best_option.delta:.2f}")
            
            return {
                "symbol": f"NIFTY{best_option.strike}{signal_type}",  # Zerodha format
                "strike": best_option.strike,
                "delta": best_option.delta,
                "option_type": signal_type,
                "instrument_type": "OPTIONS",
                "ltp": best_option.ltp
            }
            
        except Exception as e:
            self.logger.error(f"Error selecting option instrument: {e}")
            return None

    async def place(self, plan: Dict) -> Optional[Dict]:
        """Place a new trade with OCO orders for target and stop"""
        try:
            # Basic validation
            required_fields = ["direction", "entry_price", "stop_price", "target_1", "qty"]
            if not all(field in plan for field in required_fields):
                self.logger.error(f"Missing required fields in plan: {plan}")
                return None

            # Select appropriate instrument (options with delta >= 0.50 or index)
            instrument = await self._select_option_instrument(plan)
            if not instrument:
                self.logger.error("Failed to select suitable instrument")
                return None
            
            # Verify delta requirement for options
            if instrument["instrument_type"] == "OPTIONS":
                if instrument["delta"] < plan.get("min_delta", 0.50):
                    self.logger.warning(f"Option delta {instrument['delta']:.2f} below minimum {plan.get('min_delta', 0.50)}")
                    return None
                
                self.logger.info(f"Trading {instrument['option_type']} option with delta {instrument['delta']:.2f}")

            entry_side = "BUY"  # Always BUY options or index
            exit_side = "SELL"  # Always SELL to exit
            
            # Place main entry order
            entry_order = await self.broker.place_market_order(
                symbol=instrument["symbol"],
                side=entry_side,
                quantity=plan["qty"]
            )
            
            if not entry_order:
                self.logger.error("Failed to place entry order")
                return None
                
            # Wait for fill and get average price
            filled_price = await self.broker.wait_for_fill(entry_order["order_id"])
            if not filled_price:
                self.logger.error("Entry order not filled")
                return None
                
            # For options, calculate stop and target based on option premium
            if instrument["instrument_type"] == "OPTIONS":
                # Stop loss at 50% of premium paid
                stop_price = filled_price * 0.5
                # Target at 100% gain (2x premium)
                target_price = filled_price * 2.0
            else:
                # Use provided levels for index trading
                stop_price = plan["stop_price"]
                target_price = plan["target_1"]
                
            # Place OCO orders for target and stop
            stop_order = await self.broker.place_sl_order(
                symbol=instrument["symbol"],
                side=exit_side,
                quantity=plan["qty"],
                trigger_price=stop_price
            )
            
            target_order = await self.broker.place_limit_order(
                symbol=instrument["symbol"],
                side=exit_side,
                quantity=plan["qty"],
                price=target_price
            )
            
            trade = {
                **plan,
                "instrument": instrument,
                "entry_order_id": entry_order["order_id"],
                "stop_order_id": stop_order["order_id"] if stop_order else None,
                "target_order_id": target_order["order_id"] if target_order else None,
                "filled_price": filled_price,
                "stop_price": stop_price,
                "target_price": target_price,
                "entry_time": datetime.now().isoformat(),
                "status": "ACTIVE"
            }
            
            self._active_orders[entry_order["order_id"]] = trade
            self.logger.info(f"Trade executed: {trade}")
            return trade

        except Exception as e:
            self.logger.error(f"Error executing trade: {str(e)}")
            return None

    async def check_exits(self) -> None:
        """Monitor and handle exit conditions for active trades"""
        try:
            for order_id, trade in list(self._active_orders.items()):
                # Check if stop or target was hit
                stop_status = await self.broker.get_order_status(trade["stop_order_id"])
                target_status = await self.broker.get_order_status(trade["target_order_id"])
                
                if stop_status == "COMPLETE":
                    trade["exit_reason"] = "STOP_LOSS"
                    trade["status"] = "CLOSED"
                    del self._active_orders[order_id]
                    self.logger.info(f"Trade stopped out: {trade}")
                    
                elif target_status == "COMPLETE":
                    trade["exit_reason"] = "TARGET_HIT"
                    trade["status"] = "CLOSED"
                    del self._active_orders[order_id]
                    self.logger.info(f"Trade target hit: {trade}")
                    
                # TODO: Add strategy-based exit conditions here
                
        except Exception as e:
            self.logger.error(f"Error checking exits: {str(e)}")

    async def cancel_all(self) -> None:
        """Cancel all active orders"""
        try:
            for trade in self._active_orders.values():
                for order_id in [trade["stop_order_id"], trade["target_order_id"]]:
                    if order_id:
                        await self.broker.cancel_order(order_id)
            self._active_orders.clear()
            self.logger.info("All orders cancelled")
        except Exception as e:
            self.logger.error(f"Error cancelling orders: {str(e)}")
