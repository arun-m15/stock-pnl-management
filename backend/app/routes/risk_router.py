from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import get_current_user
from app.models import Position, Trade
from typing import Dict

router = APIRouter()

@router.get("/metrics")
async def get_risk_metrics(
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> Dict:
    """Calculate and return risk metrics"""
    
    # Get all positions
    positions = db.query(Position).filter(
        Position.user_id == user_id,
        Position.quantity > 0,
        Position.is_deleted == False
    ).all()
    
    # Get recent trades
    from datetime import datetime, timedelta
    cutoff_date = datetime.utcnow() - timedelta(days=7)
    
    recent_trades = db.query(Trade).filter(
        Trade.user_id == user_id,
        Trade.trade_date >= cutoff_date,
        Trade.is_deleted == False
    ).all()
    
    # Calculate metrics
    total_invested = sum(p.total_investment or 0 for p in positions)
    total_at_risk = total_invested
    
    # Calculate max drawdown (simplified)
    closed_trades = [t for t in recent_trades if t.is_closed]
    losing_trades = [t for t in closed_trades if (t.realized_pnl or 0) < 0]
    max_loss = min([t.realized_pnl for t in losing_trades]) if losing_trades else 0
    max_drawdown_percent = (max_loss / total_invested * 100) if total_invested > 0 else 0
    
    # Calculate concentration risk
    concentration_levels = []
    for pos in positions:
        if total_invested > 0:
            concentration = (pos.total_investment / total_invested) * 100
            concentration_levels.append(concentration)
    
    concentration_risk = max(concentration_levels) if concentration_levels else 0
    
    # Capital exposure percent
    capital_exposure_percent = (total_at_risk / total_invested * 100) if total_invested > 0 else 0
    
    # Over-trading detection
    trades_last_7_days = len(recent_trades)
    over_trading_alert = trades_last_7_days > 20
    
    # Risk per trade percent
    if recent_trades:
        avg_trade_loss = sum(max(0, -1 * (t.realized_pnl or 0)) for t in recent_trades) / len(recent_trades) if recent_trades else 0
        risk_per_trade = (avg_trade_loss / total_invested * 100) if total_invested > 0 else 0
    else:
        risk_per_trade = 0
    
    # Recommended position size (Kelly Criterion approximation)
    win_loss = db.query(Trade).filter(
        Trade.user_id == user_id,
        Trade.is_closed == True,
        Trade.is_deleted == False
    ).all()
    
    if win_loss:
        wins = sum(1 for t in win_loss if (t.realized_pnl or 0) > 0)
        losses = sum(1 for t in win_loss if (t.realized_pnl or 0) < 0)
        win_rate = wins / len(win_loss) if win_loss else 0
        
        # Conservative Kelly: recommend 25% of Kelly
        if losses > 0:
            avg_win = sum(t.realized_pnl for t in win_loss if (t.realized_pnl or 0) > 0) / wins if wins > 0 else 0
            avg_loss = abs(sum(t.realized_pnl for t in win_loss if (t.realized_pnl or 0) < 0) / losses)
            
            if avg_loss > 0:
                kelly_fraction = (win_rate - (1 - win_rate) * (avg_loss / avg_win))
                recommended_position_size = max(0, kelly_fraction * 0.25 * 100)
            else:
                recommended_position_size = 2.0
        else:
            recommended_position_size = 5.0
    else:
        recommended_position_size = 2.0
    
    return {
        "risk_per_trade_percent": round(risk_per_trade, 2),
        "capital_exposure_percent": round(capital_exposure_percent, 2),
        "max_drawdown_percent": round(max_drawdown_percent, 2),
        "concentration_risk": round(concentration_risk, 2),
        "over_trading_alert": over_trading_alert,
        "trades_last_7_days": trades_last_7_days,
        "recommended_position_size_percent": round(recommended_position_size, 2),
        "total_capital_at_risk": round(total_at_risk, 2)
    }

@router.get("/alerts")
async def get_risk_alerts(
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> Dict:
    """Get active risk alerts"""
    
    metrics = await get_risk_metrics(user_id, db)
    alerts = []
    
    if metrics['over_trading_alert']:
        alerts.append({
            "type": "over_trading",
            "severity": "high",
            "message": f"High trading frequency detected: {metrics['trades_last_7_days']} trades in 7 days",
            "recommendation": "Consider reducing trade frequency to improve decision quality"
        })
    
    if metrics['concentration_risk'] > 40:
        alerts.append({
            "type": "concentration",
            "severity": "high",
            "message": f"High concentration risk: {metrics['concentration_risk']:.1f}% in single position",
            "recommendation": "Consider diversifying your portfolio"
        })
    
    if metrics['max_drawdown_percent'] < -10:
        alerts.append({
            "type": "drawdown",
            "severity": "medium",
            "message": f"Significant drawdown detected: {metrics['max_drawdown_percent']:.1f}%",
            "recommendation": "Review your trading strategy and risk management"
        })
    
    if metrics['capital_exposure_percent'] > 80:
        alerts.append({
            "type": "capital_exposure",
            "severity": "high",
            "message": f"High capital exposure: {metrics['capital_exposure_percent']:.1f}% of capital at risk",
            "recommendation": "Maintain some capital reserves for opportunities"
        })
    
    return {
        "alerts": alerts,
        "alert_count": len(alerts)
    }
