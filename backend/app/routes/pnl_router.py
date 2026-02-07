from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import get_current_user
from app.services.pnl_service import PnLService
from app.schemas import DailyPnLSummary
from datetime import datetime, timedelta

router = APIRouter()

@router.get("/today", response_model=DailyPnLSummary)
async def get_today_pnl(
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get today's P&L summary"""
    
    pnl_data = PnLService.calculate_daily_pnl(
        db=db,
        user_id=user_id,
        date=datetime.utcnow()
    )
    
    return pnl_data

@router.get("/period", response_model=dict)
async def get_period_pnl(
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db),
    days: int = Query(30, ge=1, le=365)
):
    """Get P&L for a period"""
    
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=days)
    
    pnl_data = PnLService.get_period_pnl(
        db=db,
        user_id=user_id,
        start_date=start_date,
        end_date=end_date
    )
    
    return pnl_data

@router.post("/compare")
async def compare_broker_pnl(
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db),
    broker_pnl: float = Query(...),
    start_date: datetime = Query(...),
    end_date: datetime = Query(...)
):
    """Compare user's calculated P&L with broker statement"""
    
    user_pnl = PnLService.get_period_pnl(
        db=db,
        user_id=user_id,
        start_date=start_date,
        end_date=end_date
    )
    
    match_score = PnLService.calculate_broker_match_score(
        db=db,
        user_id=user_id,
        broker_statement_pnl=broker_pnl,
        user_calculated_pnl=user_pnl['total_pnl']
    )
    
    return {
        "user_calculated_pnl": user_pnl['total_pnl'],
        "broker_statement_pnl": broker_pnl,
        "difference": round(abs(broker_pnl - user_pnl['total_pnl']), 2),
        "match_score_percent": match_score,
        "user_pnl_details": user_pnl
    }
