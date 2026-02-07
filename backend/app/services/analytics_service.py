from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.models import Trade, Position, User
from typing import Dict, List

class AnalyticsService:
    """
    Service for generating trading analytics and insights.
    """
    
    @staticmethod
    def get_best_worst_performers(
        db: Session,
        user_id: str,
        limit: int = 5
    ) -> Dict:
        """Get best and worst performing stocks"""
        
        positions = db.query(Position).filter(
            Position.user_id == user_id,
            Position.is_deleted == False
        ).all()
        
        if not positions:
            return {"best": [], "worst": []}
        
        # Sort by unrealized P&L
        sorted_positions = sorted(positions, key=lambda x: x.unrealized_pnl or 0, reverse=True)
        
        best = [
            {
                "symbol": p.stock_symbol,
                "name": p.stock_name,
                "pnl": p.unrealized_pnl,
                "pnl_percent": p.unrealized_pnl_percent
            }
            for p in sorted_positions[:limit]
        ]
        
        worst = [
            {
                "symbol": p.stock_symbol,
                "name": p.stock_name,
                "pnl": p.unrealized_pnl,
                "pnl_percent": p.unrealized_pnl_percent
            }
            for p in sorted_positions[-limit:]
        ]
        
        return {"best": best, "worst": worst}
    
    @staticmethod
    def get_charges_impact(
        db: Session,
        user_id: str,
        days: int = 30
    ) -> Dict:
        """Calculate charges impact on profits"""
        
        start_date = datetime.utcnow() - timedelta(days=days)
        
        trades = db.query(Trade).filter(
            Trade.user_id == user_id,
            Trade.trade_date >= start_date,
            Trade.is_deleted == False
        ).all()
        
        total_charges = sum(t.total_charges or 0 for t in trades)
        total_pnl = sum(t.realized_pnl or 0 for t in trades if t.is_closed)
        
        # Without charges, P&L would be higher
        pnl_without_charges = total_pnl + total_charges
        
        impact_percent = (total_charges / abs(pnl_without_charges) * 100) if pnl_without_charges != 0 else 0
        
        return {
            "total_charges": round(total_charges, 2),
            "realized_pnl": round(total_pnl, 2),
            "pnl_without_charges": round(pnl_without_charges, 2),
            "charges_impact_percent": round(impact_percent, 2),
            "period_days": days
        }
    
    @staticmethod
    def get_capital_allocation(db: Session, user_id: str) -> Dict:
        """Get capital allocation across holdings"""
        
        positions = db.query(Position).filter(
            Position.user_id == user_id,
            Position.quantity > 0,
            Position.is_deleted == False
        ).all()
        
        total_invested = sum(p.total_investment or 0 for p in positions)
        
        allocation = []
        for p in positions:
            if total_invested > 0:
                percent = (p.total_investment / total_invested) * 100
            else:
                percent = 0
            
            allocation.append({
                "symbol": p.stock_symbol,
                "name": p.stock_name,
                "invested": round(p.total_investment, 2),
                "percent_allocation": round(percent, 2),
                "current_value": round(p.current_value, 2),
                "quantity": p.quantity
            })
        
        # Sort by allocation
        allocation.sort(key=lambda x: x['percent_allocation'], reverse=True)
        
        return {
            "total_capital_invested": round(total_invested, 2),
            "allocation": allocation
        }
    
    @staticmethod
    def get_win_loss_analysis(
        db: Session,
        user_id: str,
        days: int = 30
    ) -> Dict:
        """Get win/loss ratio and statistics"""
        
        start_date = datetime.utcnow() - timedelta(days=days)
        
        closed_trades = db.query(Trade).filter(
            Trade.user_id == user_id,
            Trade.is_closed == True,
            Trade.trade_date >= start_date,
            Trade.is_deleted == False
        ).all()
        
        winning_trades = [t for t in closed_trades if (t.realized_pnl or 0) > 0]
        losing_trades = [t for t in closed_trades if (t.realized_pnl or 0) < 0]
        breakeven_trades = [t for t in closed_trades if (t.realized_pnl or 0) == 0]
        
        total_trades = len(closed_trades)
        win_ratio = (len(winning_trades) / total_trades * 100) if total_trades > 0 else 0
        
        avg_win = sum(t.realized_pnl or 0 for t in winning_trades) / len(winning_trades) if winning_trades else 0
        avg_loss = sum(t.realized_pnl or 0 for t in losing_trades) / len(losing_trades) if losing_trades else 0
        
        profit_factor = abs(avg_win / avg_loss) if avg_loss != 0 else 0
        
        return {
            "total_trades": total_trades,
            "winning_trades": len(winning_trades),
            "losing_trades": len(losing_trades),
            "breakeven_trades": len(breakeven_trades),
            "win_ratio_percent": round(win_ratio, 2),
            "avg_winning_trade": round(avg_win, 2),
            "avg_losing_trade": round(avg_loss, 2),
            "profit_factor": round(profit_factor, 2),
            "period_days": days
        }
