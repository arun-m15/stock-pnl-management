from sqlalchemy.orm import Session
from app.models import PnLSnapshot, Trade, Position, User
from datetime import datetime, timedelta
from typing import Optional
import uuid

class PnLService:
    """
    Service for calculating and tracking P&L snapshots.
    Provides daily, weekly, and custom period P&L reports.
    """
    
    @staticmethod
    def calculate_daily_pnl(
        db: Session,
        user_id: str,
        date: datetime
    ) -> dict:
        """Calculate daily P&L snapshot"""
        
        start_date = date.replace(hour=0, minute=0, second=0, microsecond=0)
        end_date = start_date + timedelta(days=1)
        
        # Get closed trades for the day
        closed_trades = db.query(Trade).filter(
            Trade.user_id == user_id,
            Trade.is_closed == True,
            Trade.trade_date >= start_date,
            Trade.trade_date < end_date,
            Trade.is_deleted == False
        ).all()
        
        realized_pnl = sum(t.realized_pnl or 0 for t in closed_trades)
        total_charges = sum(t.total_charges or 0 for t in closed_trades)
        winning_trades = sum(1 for t in closed_trades if (t.realized_pnl or 0) > 0)
        losing_trades = sum(1 for t in closed_trades if (t.realized_pnl or 0) < 0)
        trades_count = len(closed_trades)
        
        # Get unrealized P&L from positions
        positions = db.query(Position).filter(
            Position.user_id == user_id,
            Position.quantity > 0,
            Position.is_deleted == False
        ).all()
        
        unrealized_pnl = sum(p.unrealized_pnl or 0 for p in positions)
        capital_at_risk = sum(p.total_investment or 0 for p in positions)
        
        total_pnl = realized_pnl + unrealized_pnl
        win_ratio = (winning_trades / trades_count * 100) if trades_count > 0 else 0
        
        return {
            "date": start_date,
            "realized_pnl": round(realized_pnl, 2),
            "unrealized_pnl": round(unrealized_pnl, 2),
            "total_pnl": round(total_pnl, 2),
            "total_charges": round(total_charges, 2),
            "capital_at_risk": round(capital_at_risk, 2),
            "trades_count": trades_count,
            "winning_trades": winning_trades,
            "losing_trades": losing_trades,
            "win_ratio": round(win_ratio, 2)
        }
    
    @staticmethod
    def save_daily_snapshot(db: Session, user_id: str, pnl_data: dict) -> PnLSnapshot:
        """Save daily P&L snapshot to database"""
        
        snapshot = PnLSnapshot(
            id=str(uuid.uuid4()),
            user_id=user_id,
            snapshot_date=pnl_data['date'],
            realized_pnl=pnl_data['realized_pnl'],
            unrealized_pnl=pnl_data['unrealized_pnl'],
            total_pnl=pnl_data['total_pnl'],
            total_charges=pnl_data['total_charges'],
            capital_at_risk=pnl_data['capital_at_risk'],
            trades_count=pnl_data['trades_count'],
            winning_trades=pnl_data['winning_trades'],
            losing_trades=pnl_data['losing_trades'],
            win_ratio=pnl_data['win_ratio']
        )
        
        db.add(snapshot)
        db.commit()
        db.refresh(snapshot)
        
        return snapshot
    
    @staticmethod
    def get_period_pnl(
        db: Session,
        user_id: str,
        start_date: datetime,
        end_date: datetime
    ) -> dict:
        """Get P&L for a date range"""
        
        snapshots = db.query(PnLSnapshot).filter(
            PnLSnapshot.user_id == user_id,
            PnLSnapshot.snapshot_date >= start_date,
            PnLSnapshot.snapshot_date < end_date
        ).all()
        
        if not snapshots:
            return {
                "realized_pnl": 0,
                "unrealized_pnl": 0,
                "total_pnl": 0,
                "total_charges": 0,
                "avg_daily_pnl": 0,
                "best_day_pnl": 0,
                "worst_day_pnl": 0,
                "days_with_profit": 0,
                "days_with_loss": 0
            }
        
        realized_pnl = sum(s.realized_pnl for s in snapshots)
        total_charges = sum(s.total_charges for s in snapshots)
        unrealized_pnl = snapshots[-1].unrealized_pnl if snapshots else 0
        total_pnl = realized_pnl + unrealized_pnl
        
        daily_pnls = [s.total_pnl for s in snapshots]
        days_with_profit = sum(1 for p in daily_pnls if p > 0)
        days_with_loss = sum(1 for p in daily_pnls if p < 0)
        avg_daily_pnl = sum(daily_pnls) / len(daily_pnls) if daily_pnls else 0
        best_day_pnl = max(daily_pnls) if daily_pnls else 0
        worst_day_pnl = min(daily_pnls) if daily_pnls else 0
        
        return {
            "realized_pnl": round(realized_pnl, 2),
            "unrealized_pnl": round(unrealized_pnl, 2),
            "total_pnl": round(total_pnl, 2),
            "total_charges": round(total_charges, 2),
            "avg_daily_pnl": round(avg_daily_pnl, 2),
            "best_day_pnl": round(best_day_pnl, 2),
            "worst_day_pnl": round(worst_day_pnl, 2),
            "days_with_profit": days_with_profit,
            "days_with_loss": days_with_loss
        }
    
    @staticmethod
    def calculate_broker_match_score(
        db: Session,
        user_id: str,
        broker_statement_pnl: float,
        user_calculated_pnl: float
    ) -> float:
        """
        Calculate match percentage between user's calculated P&L and broker's P&L.
        Returns percentage match (0-100).
        """
        
        if broker_statement_pnl == 0:
            return 100.0 if user_calculated_pnl == 0 else 0.0
        
        difference = abs(broker_statement_pnl - user_calculated_pnl)
        match_percent = max(0, 100 - (difference / abs(broker_statement_pnl) * 100))
        
        return round(match_percent, 2)
