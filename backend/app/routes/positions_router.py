from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import get_current_user
from app.services.trade_service import TradeService
from app.schemas import PositionResponse
from typing import List

router = APIRouter()

@router.get("", response_model=List[PositionResponse])
async def get_holdings(
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all open positions"""
    
    positions = TradeService.get_holdings(db=db, user_id=user_id)
    return positions

@router.get("/{symbol}")
async def get_position(
    symbol: str,
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific position"""
    
    from app.models import Position
    
    position = db.query(Position).filter(
        Position.user_id == user_id,
        Position.stock_symbol == symbol,
        Position.quantity > 0,
        Position.is_deleted == False
    ).first()
    
    if not position:
        raise HTTPException(status_code=404, detail="Position not found")
    
    return position
