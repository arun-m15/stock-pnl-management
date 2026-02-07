from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime
from enum import Enum

# Auth Schemas
class UserCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: str
    phone: Optional[str] = None

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"

class UserResponse(BaseModel):
    id: str
    email: str
    full_name: str
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

# Trade Schemas
class TradeType(str, Enum):
    INTRADAY = "intraday"
    HOLDING = "holding"
    FO = "fo"
    MF = "mf"

class TradeAction(str, Enum):
    BUY = "buy"
    SELL = "sell"

class TradeCreate(BaseModel):
    stock_symbol: str
    stock_name: str
    action: TradeAction
    trade_type: TradeType
    quantity: int
    buy_price: float
    sell_price: Optional[float] = None
    trade_date: datetime
    brokerage: Optional[float] = None
    stt: Optional[float] = None
    exchange_charges: Optional[float] = None
    gst: Optional[float] = None
    stamp_duty: Optional[float] = None

class TradeUpdate(BaseModel):
    stock_symbol: Optional[str] = None
    quantity: Optional[int] = None
    buy_price: Optional[float] = None
    sell_price: Optional[float] = None
    trade_date: Optional[datetime] = None
    brokerage: Optional[float] = None
    stt: Optional[float] = None
    exchange_charges: Optional[float] = None
    gst: Optional[float] = None
    stamp_duty: Optional[float] = None

class TradeResponse(BaseModel):
    id: str
    stock_symbol: str
    stock_name: str
    action: TradeAction
    trade_type: TradeType
    quantity: int
    buy_price: float
    sell_price: Optional[float]
    trade_date: datetime
    total_charges: float
    realized_pnl: Optional[float]
    realized_pnl_percent: Optional[float]
    is_closed: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

# Position Schemas
class PositionResponse(BaseModel):
    id: str
    stock_symbol: str
    stock_name: str
    quantity: int
    avg_buy_price: float
    current_price: float
    unrealized_pnl: float
    unrealized_pnl_percent: float
    total_investment: float
    current_value: float
    
    class Config:
        from_attributes = True

# P&L Schemas
class DailyPnLSummary(BaseModel):
    date: datetime
    realized_pnl: float
    unrealized_pnl: float
    total_pnl: float
    total_charges: float
    capital_at_risk: float
    trades_count: int
    winning_trades: int
    losing_trades: int
    win_ratio: float

# Charges Schemas
class ChargesBreakdown(BaseModel):
    brokerage: float
    stt: float
    exchange_charges: float
    gst: float
    stamp_duty: float
    total_charges: float

class ChargesCalculation(BaseModel):
    buy_value: float
    sell_value: float
    charges_breakdown: ChargesBreakdown
    net_pnl: float
    pnl_percent: float

# Statement Schemas
class StatementUpload(BaseModel):
    broker_name: str
    file_name: str
    file_type: str

class StatementResponse(BaseModel):
    id: str
    broker_name: str
    file_name: str
    trades_count: int
    status: str
    uploaded_at: datetime
    processed_at: Optional[datetime]
    
    class Config:
        from_attributes = True

# News Schemas
class NewsResponse(BaseModel):
    id: str
    title: str
    content: str
    source: str
    news_type: str
    related_symbols: List[str]
    impact_level: str
    published_at: datetime
    
    class Config:
        from_attributes = True

# Journal Schemas
class TradeJournalCreate(BaseModel):
    trade_id: Optional[str] = None
    reason: str
    emotion_tag: str
    mistake_tag: Optional[str] = None
    notes: Optional[str] = None

class TradeJournalResponse(BaseModel):
    id: str
    trade_id: Optional[str]
    reason: str
    emotion_tag: str
    mistake_tag: Optional[str]
    notes: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True

# Analytics Schemas
class TradingAnalytics(BaseModel):
    best_performer: Optional[str]
    worst_performer: Optional[str]
    avg_winning_trade: float
    avg_losing_trade: float
    profit_factor: float
    win_loss_ratio: float
    charges_impact_percent: float
    total_capital_deployed: float
    current_capital: float

# Risk Schemas
class RiskMetrics(BaseModel):
    risk_per_trade_percent: float
    capital_exposure_percent: float
    max_drawdown_percent: float
    concentration_risk: float
    over_trading_alert: bool
    recommended_position_size: float
