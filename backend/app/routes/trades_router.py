from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import get_current_user
from app.services.trade_service import TradeService
from app.schemas import TradeCreate, TradeResponse, TradeAction, TradeType, TradeUpdate
from app.models import Trade
from datetime import datetime
from typing import List

router = APIRouter()

@router.post("", response_model=TradeResponse)
async def create_trade(
    trade: TradeCreate,
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new trade record"""
    
    created_trade = TradeService.create_trade(
        db=db,
        user_id=user_id,
        stock_symbol=trade.stock_symbol,
        stock_name=trade.stock_name,
        action=trade.action,
        trade_type=trade.trade_type,
        quantity=trade.quantity,
        buy_price=trade.buy_price,
        sell_price=trade.sell_price,
        trade_date=trade.trade_date,
        charges={
            'brokerage': trade.brokerage or 0,
            'stt': trade.stt or 0,
            'exchange_charges': trade.exchange_charges or 0,
            'gst': trade.gst or 0,
            'stamp_duty': trade.stamp_duty or 0,
            'total_charges': sum([
                trade.brokerage or 0,
                trade.stt or 0,
                trade.exchange_charges or 0,
                trade.gst or 0,
                trade.stamp_duty or 0
            ])
        } if any([trade.brokerage, trade.stt, trade.exchange_charges, trade.gst, trade.stamp_duty]) else None
    )
    
    return created_trade

@router.get("", response_model=dict)
async def get_trades(
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    trade_type: str = Query(None),
    stock_symbol: str = Query(None),
    is_closed: bool = Query(None)
):
    """Get user's trades with pagination and filters"""
    
    trades, total = TradeService.get_user_trades(
        db=db,
        user_id=user_id,
        skip=skip,
        limit=limit,
        trade_type=trade_type,
        stock_symbol=stock_symbol,
        is_closed=is_closed
    )
    
    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "trades": trades
    }

@router.get("/today", response_model=List[TradeResponse])
async def get_today_trades(
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all trades for today"""
    
    trades = TradeService.get_daily_trades(
        db=db,
        user_id=user_id,
        date=datetime.utcnow()
    )
    
    return trades

@router.get("/{trade_id}", response_model=TradeResponse)
async def get_trade(
    trade_id: str,
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific trade"""
    
    trade = db.query(Trade).filter(
        Trade.id == trade_id,
        Trade.user_id == user_id,
        Trade.is_deleted == False
    ).first()
    
    if not trade:
        raise HTTPException(status_code=404, detail="Trade not found")
    
    return trade

@router.put("/{trade_id}", response_model=TradeResponse)
async def update_trade(
    trade_id: str,
    trade_update: TradeUpdate,
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update a trade"""
    
    update_data = trade_update.model_dump(exclude_unset=True)
    
    updated_trade = TradeService.update_trade(
        db=db,
        trade_id=trade_id,
        user_id=user_id,
        **update_data
    )
    
    if not updated_trade:
        raise HTTPException(status_code=404, detail="Trade not found")
    
    return updated_trade

@router.delete("/{trade_id}")
async def delete_trade(
    trade_id: str,
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a trade (soft delete)"""
    
    if not TradeService.delete_trade(db, trade_id, user_id):
        raise HTTPException(status_code=404, detail="Trade not found")
    
    return {"message": "Trade deleted successfully"}
