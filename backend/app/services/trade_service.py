from sqlalchemy.orm import Session
from app.models import Trade, Position, User, TradeType, TradeAction
from app.services.charges_engine import ChargesEngine
from datetime import datetime, timedelta
from typing import List, Optional
import uuid

class TradeService:
    """
    Service for managing trades.
    Handles CRUD operations, P&L calculations, and position tracking.
    """
    
    @staticmethod
    def create_trade(
        db: Session,
        user_id: str,
        stock_symbol: str,
        stock_name: str,
        action: TradeAction,
        trade_type: TradeType,
        quantity: int,
        buy_price: float,
        sell_price: Optional[float],
        trade_date: datetime,
        charges: dict = None
    ) -> Trade:
        """Create a new trade record"""
        
        trade_id = str(uuid.uuid4())
        
        # Calculate charges if not provided
        if not charges:
            buy_value = quantity * buy_price
            charges = ChargesEngine.calculate_buy_charges(
                transaction_value=buy_value,
                trade_type=trade_type.value,
                quantity=quantity,
                price=buy_price
            )
        
        # If sell price provided, calculate P&L
        realized_pnl = None
        realized_pnl_percent = None
        
        if sell_price:
            sell_value = quantity * sell_price
            sell_charges = ChargesEngine.calculate_sell_charges(
                transaction_value=sell_value,
                trade_type=trade_type.value,
                quantity=quantity,
                price=sell_price
            )
            
            pnl_result = ChargesEngine.calculate_pnl(
                buy_value=buy_value,
                buy_charges=charges,
                sell_value=sell_value,
                sell_charges=sell_charges,
                quantity=quantity
            )
            
            realized_pnl = pnl_result['realized_pnl']
            realized_pnl_percent = pnl_result['realized_pnl_percent']
        
        trade = Trade(
            id=trade_id,
            user_id=user_id,
            stock_symbol=stock_symbol,
            stock_name=stock_name,
            action=action,
            trade_type=trade_type,
            quantity=quantity,
            buy_price=buy_price,
            sell_price=sell_price,
            trade_date=trade_date,
            brokerage=charges.get('brokerage', 0),
            stt=charges.get('stt', 0),
            exchange_charges=charges.get('exchange_charges', 0),
            gst=charges.get('gst', 0),
            stamp_duty=charges.get('stamp_duty', 0),
            total_charges=charges.get('total_charges', 0),
            realized_pnl=realized_pnl,
            realized_pnl_percent=realized_pnl_percent,
            is_closed=sell_price is not None
        )
        
        db.add(trade)
        db.commit()
        db.refresh(trade)
        
        # Update or create position
        TradeService._update_position(db, user_id, stock_symbol, stock_name, trade)
        
        return trade
    
    @staticmethod
    def get_user_trades(
        db: Session,
        user_id: str,
        skip: int = 0,
        limit: int = 50,
        trade_type: Optional[str] = None,
        stock_symbol: Optional[str] = None,
        is_closed: Optional[bool] = None
    ) -> tuple:
        """Get paginated trades for user with optional filters"""
        
        query = db.query(Trade).filter(
            Trade.user_id == user_id,
            Trade.is_deleted == False
        )
        
        if trade_type:
            query = query.filter(Trade.trade_type == trade_type)
        if stock_symbol:
            query = query.filter(Trade.stock_symbol == stock_symbol)
        if is_closed is not None:
            query = query.filter(Trade.is_closed == is_closed)
        
        total = query.count()
        trades = query.order_by(Trade.trade_date.desc()).offset(skip).limit(limit).all()
        
        return trades, total
    
    @staticmethod
    def get_daily_trades(
        db: Session,
        user_id: str,
        date: datetime
    ) -> List[Trade]:
        """Get all trades for a specific date"""
        
        start_date = date.replace(hour=0, minute=0, second=0, microsecond=0)
        end_date = start_date + timedelta(days=1)
        
        return db.query(Trade).filter(
            Trade.user_id == user_id,
            Trade.trade_date >= start_date,
            Trade.trade_date < end_date,
            Trade.is_deleted == False
        ).all()
    
    @staticmethod
    def update_trade(
        db: Session,
        trade_id: str,
        user_id: str,
        **kwargs
    ) -> Trade:
        """Update a trade record"""
        
        trade = db.query(Trade).filter(
            Trade.id == trade_id,
            Trade.user_id == user_id,
            Trade.is_deleted == False
        ).first()
        
        if not trade:
            return None
        
        # Recalculate charges if needed
        if any(k in kwargs for k in ['buy_price', 'sell_price', 'quantity']):
            buy_value = (kwargs.get('quantity') or trade.quantity) * (kwargs.get('buy_price') or trade.buy_price)
            buy_charges = ChargesEngine.calculate_buy_charges(
                transaction_value=buy_value,
                trade_type=trade.trade_type.value,
                quantity=kwargs.get('quantity') or trade.quantity,
                price=kwargs.get('buy_price') or trade.buy_price
            )
            
            for key, value in buy_charges.items():
                setattr(trade, key, value)
        
        for key, value in kwargs.items():
            if hasattr(trade, key):
                setattr(trade, key, value)
        
        trade.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(trade)
        
        return trade
    
    @staticmethod
    def delete_trade(db: Session, trade_id: str, user_id: str) -> bool:
        """Soft delete a trade (immutable trading records)"""
        
        trade = db.query(Trade).filter(
            Trade.id == trade_id,
            Trade.user_id == user_id
        ).first()
        
        if trade:
            trade.is_deleted = True
            trade.updated_at = datetime.utcnow()
            db.commit()
            return True
        
        return False
    
    @staticmethod
    def _update_position(
        db: Session,
        user_id: str,
        stock_symbol: str,
        stock_name: str,
        trade: Trade
    ):
        """Update position based on trade"""
        
        position = db.query(Position).filter(
            Position.user_id == user_id,
            Position.stock_symbol == stock_symbol,
            Position.is_deleted == False
        ).first()
        
        if not position:
            position = Position(
                id=str(uuid.uuid4()),
                user_id=user_id,
                stock_symbol=stock_symbol,
                stock_name=stock_name,
                quantity=0,
                avg_buy_price=0,
                current_price=0
            )
            db.add(position)
        
        if trade.action == TradeAction.BUY:
            # Update average buy price
            total_quantity = position.quantity + trade.quantity
            if total_quantity > 0:
                position.avg_buy_price = (
                    (position.quantity * position.avg_buy_price + trade.quantity * trade.buy_price) / 
                    total_quantity
                )
            position.quantity = total_quantity
        elif trade.action == TradeAction.SELL:
            position.quantity = max(0, position.quantity - trade.quantity)
        
        position.last_updated = datetime.utcnow()
        db.commit()
    
    @staticmethod
    def get_holdings(db: Session, user_id: str) -> List[Position]:
        """Get all open positions"""
        
        return db.query(Position).filter(
            Position.user_id == user_id,
            Position.quantity > 0,
            Position.is_deleted == False
        ).all()
