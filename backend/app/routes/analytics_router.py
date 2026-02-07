from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import get_current_user
from app.services.analytics_service import AnalyticsService

router = APIRouter()

@router.get("/overview")
async def get_analytics_overview(
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db),
    days: int = Query(30, ge=1, le=365)
):
    """Get comprehensive trading analytics"""
    
    best_worst = AnalyticsService.get_best_worst_performers(db, user_id)
    charges_impact = AnalyticsService.get_charges_impact(db, user_id, days)
    capital_allocation = AnalyticsService.get_capital_allocation(db, user_id)
    win_loss = AnalyticsService.get_win_loss_analysis(db, user_id, days)
    
    return {
        "best_worst_performers": best_worst,
        "charges_impact": charges_impact,
        "capital_allocation": capital_allocation,
        "win_loss_analysis": win_loss,
        "period_days": days
    }

@router.get("/performers")
async def get_best_worst(
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db),
    limit: int = Query(5, ge=1, le=20)
):
    """Get best and worst performing stocks"""
    
    return AnalyticsService.get_best_worst_performers(db, user_id, limit)

@router.get("/charges-impact")
async def get_charges_impact(
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db),
    days: int = Query(30, ge=1, le=365)
):
    """Get charges impact analysis"""
    
    return AnalyticsService.get_charges_impact(db, user_id, days)

@router.get("/capital")
async def get_capital_allocation(
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get capital allocation across holdings"""
    
    return AnalyticsService.get_capital_allocation(db, user_id)

@router.get("/win-loss")
async def get_win_loss_ratio(
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db),
    days: int = Query(30, ge=1, le=365)
):
    """Get win/loss analysis"""
    
    return AnalyticsService.get_win_loss_analysis(db, user_id, days)
