import logging
from typing import Dict, List
from datetime import datetime, timedelta
import json
from decimal import Decimal
import pandas as pd
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from src.models.db_models import TradeORM
from src.infra.db import get_session

class ReportingAgent:
    def __init__(self, state):
        self.state = state
        self.logger = logging.getLogger(__name__)
        
    async def log_trade(self, trade: Dict) -> None:
        """Log trade to database for tracking and analysis"""
        try:
            async with get_session() as session:
                session: AsyncSession = session
                trade_row = TradeORM(
                    id=trade.get("entry_order_id", ""),
                    date=datetime.fromisoformat(trade["entry_time"]).date(),
                    symbol="NIFTY",
                    direction=trade["direction"],
                    qty=int(trade["qty"]),
                    entry_price=float(trade.get("filled_price", trade["entry_price"])),
                    sl_price=float(trade["stop_price"]),
                    tp_price=float(trade.get("target_1", 0)),
                    exit_price=None,
                    entry_time=datetime.fromisoformat(trade["entry_time"]),
                    exit_time=None,
                    pnl=float(trade.get("realized_pnl", 0.0)),
                    reason=trade.get("exit_reason", "ACTIVE"),
                )

                session.add(trade_row)
                await session.commit()
                self.logger.info("Trade logged to database")
                
        except Exception as e:
            self.logger.error(f"Error logging trade: {str(e)}")
            
    async def get_daily_summary(self) -> Dict:
        """Get summary of today's trading activity"""
        try:
            async with get_session() as session:
                session: AsyncSession = session
                
                today = datetime.now().date()
                stmt = select(TradeORM).where(TradeORM.date >= today)
                result = await session.execute(stmt)
                trades = result.scalars().all()
                
                if not trades:
                    return {"status": "No trades today"}
                    
                total_pnl = sum(t.pnl for t in trades)
                win_trades = sum(1 for t in trades if t.pnl > 0)
                loss_trades = sum(1 for t in trades if t.pnl < 0)
                
                return {
                    "date": today.isoformat(),
                    "total_trades": len(trades),
                    "win_trades": win_trades,
                    "loss_trades": loss_trades,
                    "win_rate": win_trades / len(trades) if trades else 0,
                    "total_pnl": float(total_pnl),
                    "avg_win": float(sum(t.pnl for t in trades if t.pnl > 0) / win_trades) if win_trades else 0,
                    "avg_loss": float(sum(t.pnl for t in trades if t.pnl < 0) / loss_trades) if loss_trades else 0,
                    "largest_win": float(max((t.pnl for t in trades), default=0)),
                    "largest_loss": float(min((t.pnl for t in trades), default=0))
                }
                
        except Exception as e:
            self.logger.error(f"Error generating daily summary: {str(e)}")
            return {"status": "Error", "message": str(e)}
            
    async def get_performance_metrics(self, days: int = 30) -> Dict:
        """Get detailed performance metrics for analysis"""
        try:
            async with get_session() as session:
                session: AsyncSession = session
                
                cutoff = datetime.now() - timedelta(days=days)
                stmt = select(TradeORM).where(TradeORM.entry_time >= cutoff)
                result = await session.execute(stmt)
                trades = result.scalars().all()
                
                if not trades:
                    return {"status": "No trades in period"}
                    
                # Convert to pandas for analysis
                df = pd.DataFrame([{
                    "date": t.entry_time.date(),
                    "pnl": float(t.pnl),
                    "direction": t.direction,
                    "exit_reason": t.exit_reason
                } for t in trades])
                
                metrics = {
                    "period_days": days,
                    "total_trades": len(trades),
                    "profitable_days": len(df[df.groupby("date")["pnl"].sum() > 0]),
                    "win_rate": len(df[df.pnl > 0]) / len(df),
                    "profit_factor": abs(df[df.pnl > 0].pnl.sum() / df[df.pnl < 0].pnl.sum()) \
                                   if len(df[df.pnl < 0]) > 0 else float('inf'),
                    "sharpe_ratio": df.pnl.mean() / df.pnl.std() if len(df) > 1 else 0,
                    "max_drawdown": self._calculate_drawdown(df.pnl),
                    "avg_trade": float(df.pnl.mean()),
                    "best_trade": float(df.pnl.max()),
                    "worst_trade": float(df.pnl.min()),
                    "std_dev": float(df.pnl.std()) if len(df) > 1 else 0,
                    "exit_reasons": df.exit_reason.value_counts().to_dict(),
                    "direction_breakdown": df.groupby("direction").agg({
                        "pnl": ["count", "mean", "sum"]
                    }).to_dict()
                }
                
                return metrics
                
        except Exception as e:
            self.logger.error(f"Error calculating performance metrics: {str(e)}")
            return {"status": "Error", "message": str(e)}
            
    def _calculate_drawdown(self, pnl_series: pd.Series) -> float:
        """Calculate maximum drawdown from PnL series"""
        if len(pnl_series) == 0:
            return 0.0
        cumulative = pnl_series.cumsum()
        rolling_max = cumulative.expanding().max()
        drawdowns = cumulative - rolling_max
        return float(abs(drawdowns.min()))