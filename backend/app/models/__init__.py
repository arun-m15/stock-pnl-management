from sqlalchemy import Column, String, Integer, Float, DateTime, Boolean, ForeignKey, Enum, JSON, Text
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.core.database import Base

class User(Base):
    __tablename__ = "users"
    
    id = Column(String, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    phone = Column(String, unique=True, nullable=True)
    hashed_password = Column(String)
    full_name = Column(String)
    is_active = Column(Boolean, default=True)
    is_deleted = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    trades = relationship("Trade", back_populates="user")
    statements = relationship("Statement", back_populates="user")
    journal = relationship("TradeJournal", back_populates="user")
    audit_logs = relationship("AuditLog", back_populates="user")

class TradeType(str, enum.Enum):
    INTRADAY = "intraday"
    HOLDING = "holding"
    FO = "fo"
    MF = "mf"

class TradeAction(str, enum.Enum):
    BUY = "buy"
    SELL = "sell"

class Trade(Base):
    __tablename__ = "trades"
    
    id = Column(String, primary_key=True, index=True)
    user_id = Column(String, ForeignKey("users.id"), index=True)
    stock_symbol = Column(String, index=True)
    stock_name = Column(String)
    action = Column(Enum(TradeAction))
    trade_type = Column(Enum(TradeType))
    quantity = Column(Integer)
    buy_price = Column(Float)
    sell_price = Column(Float, nullable=True)
    trade_date = Column(DateTime, index=True)
    settlement_date = Column(DateTime, nullable=True)
    brokerage = Column(Float)
    stt = Column(Float)
    exchange_charges = Column(Float)
    gst = Column(Float)
    stamp_duty = Column(Float)
    total_charges = Column(Float)
    realized_pnl = Column(Float, nullable=True)
    realized_pnl_percent = Column(Float, nullable=True)
    is_closed = Column(Boolean, default=False)
    is_deleted = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    user = relationship("User", back_populates="trades")
    journal = relationship("TradeJournal", back_populates="trade")

class Position(Base):
    __tablename__ = "positions"
    
    id = Column(String, primary_key=True, index=True)
    user_id = Column(String, ForeignKey("users.id"), index=True)
    stock_symbol = Column(String, index=True)
    stock_name = Column(String)
    quantity = Column(Integer)
    avg_buy_price = Column(Float)
    current_price = Column(Float)
    unrealized_pnl = Column(Float)
    unrealized_pnl_percent = Column(Float)
    total_investment = Column(Float)
    current_value = Column(Float)
    last_updated = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_deleted = Column(Boolean, default=False)

class PnLSnapshot(Base):
    __tablename__ = "pnl_snapshots"
    
    id = Column(String, primary_key=True, index=True)
    user_id = Column(String, ForeignKey("users.id"), index=True)
    snapshot_date = Column(DateTime, index=True)
    realized_pnl = Column(Float)
    unrealized_pnl = Column(Float)
    total_pnl = Column(Float)
    total_charges = Column(Float)
    capital_at_risk = Column(Float)
    trades_count = Column(Integer)
    winning_trades = Column(Integer)
    losing_trades = Column(Integer)
    win_ratio = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)

class BrokerageCharges(Base):
    __tablename__ = "brokerage_charges"
    
    id = Column(String, primary_key=True, index=True)
    user_id = Column(String, ForeignKey("users.id"), index=True)
    broker_name = Column(String)
    trade_type = Column(Enum(TradeType))
    brokerage_percent = Column(Float)
    stt_percent = Column(Float)
    exchange_charges_percent = Column(Float)
    gst_rate = Column(Float)
    stamp_duty_percent = Column(Float)
    is_default = Column(Boolean, default=False)
    is_deleted = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Statement(Base):
    __tablename__ = "statements"
    
    id = Column(String, primary_key=True, index=True)
    user_id = Column(String, ForeignKey("users.id"), index=True)
    broker_name = Column(String)
    file_name = Column(String)
    file_type = Column(String)
    uploaded_at = Column(DateTime, default=datetime.utcnow)
    processed_at = Column(DateTime, nullable=True)
    trades_count = Column(Integer)
    status = Column(String)  # pending, processed, error
    error_message = Column(Text, nullable=True)
    extracted_data = Column(JSON, nullable=True)
    is_deleted = Column(Boolean, default=False)
    
    user = relationship("User", back_populates="statements")

class News(Base):
    __tablename__ = "news"
    
    id = Column(String, primary_key=True, index=True)
    title = Column(String)
    content = Column(Text)
    source = Column(String)
    news_type = Column(String)  # flash, breaking, market_update
    related_symbols = Column(JSON)  # List of stock symbols
    impact_level = Column(String)  # high, medium, low
    published_at = Column(DateTime, index=True)
    fetched_at = Column(DateTime, default=datetime.utcnow)
    is_deleted = Column(Boolean, default=False)

class TradeJournal(Base):
    __tablename__ = "trade_journal"
    
    id = Column(String, primary_key=True, index=True)
    user_id = Column(String, ForeignKey("users.id"), index=True)
    trade_id = Column(String, ForeignKey("trades.id"), nullable=True)
    reason = Column(Text)  # Why did user take this trade?
    emotion_tag = Column(String)  # confident, greedy, fearful, etc.
    mistake_tag = Column(String, nullable=True)  # over-trading, panic selling, etc.
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_deleted = Column(Boolean, default=False)
    
    user = relationship("User", back_populates="journal")
    trade = relationship("Trade", back_populates="journal")

class AuditLog(Base):
    __tablename__ = "audit_logs"
    
    id = Column(String, primary_key=True, index=True)
    user_id = Column(String, ForeignKey("users.id"), index=True)
    action = Column(String)  # CREATE, UPDATE, DELETE, EXPORT
    entity_type = Column(String)  # TRADE, STATEMENT, etc.
    entity_id = Column(String, nullable=True)
    changes = Column(JSON, nullable=True)
    ip_address = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    is_deleted = Column(Boolean, default=False)
    
    user = relationship("User", back_populates="audit_logs")

class UserPreferences(Base):
    __tablename__ = "user_preferences"
    
    id = Column(String, primary_key=True, index=True)
    user_id = Column(String, ForeignKey("users.id"), index=True, unique=True)
    theme = Column(String, default="light")  # light, dark
    beginner_mode = Column(Boolean, default=False)
    notifications_enabled = Column(Boolean, default=True)
    default_broker = Column(String)
    default_charges_preset = Column(String, nullable=True)
    local_only_mode = Column(Boolean, default=False)
    data_retention_days = Column(Integer, default=365)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
