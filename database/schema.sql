"""Database schema and initialization"""

-- Users table
CREATE TABLE IF NOT EXISTS users (
    id VARCHAR PRIMARY KEY,
    email VARCHAR UNIQUE NOT NULL,
    phone VARCHAR UNIQUE,
    hashed_password VARCHAR NOT NULL,
    full_name VARCHAR NOT NULL,
    is_active BOOLEAN DEFAULT true,
    is_deleted BOOLEAN DEFAULT false,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_is_deleted ON users(is_deleted);

-- Trades table
CREATE TABLE IF NOT EXISTS trades (
    id VARCHAR PRIMARY KEY,
    user_id VARCHAR NOT NULL,
    stock_symbol VARCHAR NOT NULL,
    stock_name VARCHAR NOT NULL,
    action VARCHAR NOT NULL, -- 'buy', 'sell'
    trade_type VARCHAR NOT NULL, -- 'intraday', 'holding', 'fo', 'mf'
    quantity INTEGER NOT NULL,
    buy_price NUMERIC NOT NULL,
    sell_price NUMERIC,
    trade_date TIMESTAMP NOT NULL,
    settlement_date TIMESTAMP,
    brokerage NUMERIC DEFAULT 0,
    stt NUMERIC DEFAULT 0,
    exchange_charges NUMERIC DEFAULT 0,
    gst NUMERIC DEFAULT 0,
    stamp_duty NUMERIC DEFAULT 0,
    total_charges NUMERIC DEFAULT 0,
    realized_pnl NUMERIC,
    realized_pnl_percent NUMERIC,
    is_closed BOOLEAN DEFAULT false,
    is_deleted BOOLEAN DEFAULT false,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE INDEX idx_trades_user_id ON trades(user_id);
CREATE INDEX idx_trades_stock_symbol ON trades(stock_symbol);
CREATE INDEX idx_trades_trade_date ON trades(trade_date);
CREATE INDEX idx_trades_is_closed ON trades(is_closed);
CREATE INDEX idx_trades_is_deleted ON trades(is_deleted);

-- Positions table
CREATE TABLE IF NOT EXISTS positions (
    id VARCHAR PRIMARY KEY,
    user_id VARCHAR NOT NULL,
    stock_symbol VARCHAR NOT NULL,
    stock_name VARCHAR NOT NULL,
    quantity INTEGER NOT NULL,
    avg_buy_price NUMERIC NOT NULL,
    current_price NUMERIC NOT NULL,
    unrealized_pnl NUMERIC,
    unrealized_pnl_percent NUMERIC,
    total_investment NUMERIC,
    current_value NUMERIC,
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_deleted BOOLEAN DEFAULT false,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE INDEX idx_positions_user_id ON positions(user_id);
CREATE INDEX idx_positions_stock_symbol ON positions(stock_symbol);
CREATE INDEX idx_positions_quantity ON positions(quantity);

-- P&L Snapshots
CREATE TABLE IF NOT EXISTS pnl_snapshots (
    id VARCHAR PRIMARY KEY,
    user_id VARCHAR NOT NULL,
    snapshot_date TIMESTAMP NOT NULL,
    realized_pnl NUMERIC,
    unrealized_pnl NUMERIC,
    total_pnl NUMERIC,
    total_charges NUMERIC,
    capital_at_risk NUMERIC,
    trades_count INTEGER,
    winning_trades INTEGER,
    losing_trades INTEGER,
    win_ratio NUMERIC,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE INDEX idx_pnl_snapshots_user_id ON pnl_snapshots(user_id);
CREATE INDEX idx_pnl_snapshots_date ON pnl_snapshots(snapshot_date);

-- Brokerage Charges
CREATE TABLE IF NOT EXISTS brokerage_charges (
    id VARCHAR PRIMARY KEY,
    user_id VARCHAR NOT NULL,
    broker_name VARCHAR NOT NULL,
    trade_type VARCHAR NOT NULL,
    brokerage_percent NUMERIC NOT NULL,
    stt_percent NUMERIC NOT NULL,
    exchange_charges_percent NUMERIC NOT NULL,
    gst_rate NUMERIC NOT NULL,
    stamp_duty_percent NUMERIC NOT NULL,
    is_default BOOLEAN DEFAULT false,
    is_deleted BOOLEAN DEFAULT false,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE INDEX idx_charges_user_id ON brokerage_charges(user_id);

-- Statements
CREATE TABLE IF NOT EXISTS statements (
    id VARCHAR PRIMARY KEY,
    user_id VARCHAR NOT NULL,
    broker_name VARCHAR NOT NULL,
    file_name VARCHAR NOT NULL,
    file_type VARCHAR NOT NULL,
    uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    processed_at TIMESTAMP,
    trades_count INTEGER,
    status VARCHAR, -- 'pending', 'processed', 'error'
    error_message TEXT,
    extracted_data JSONB,
    is_deleted BOOLEAN DEFAULT false,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE INDEX idx_statements_user_id ON statements(user_id);
CREATE INDEX idx_statements_status ON statements(status);

-- News
CREATE TABLE IF NOT EXISTS news (
    id VARCHAR PRIMARY KEY,
    title VARCHAR NOT NULL,
    content TEXT NOT NULL,
    source VARCHAR NOT NULL,
    news_type VARCHAR NOT NULL, -- 'flash', 'breaking', 'market_update'
    related_symbols JSONB, -- Array of stock symbols
    impact_level VARCHAR, -- 'high', 'medium', 'low'
    published_at TIMESTAMP NOT NULL,
    fetched_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_deleted BOOLEAN DEFAULT false
);

CREATE INDEX idx_news_published_at ON news(published_at);
CREATE INDEX idx_news_type ON news(news_type);

-- Trade Journal
CREATE TABLE IF NOT EXISTS trade_journal (
    id VARCHAR PRIMARY KEY,
    user_id VARCHAR NOT NULL,
    trade_id VARCHAR,
    reason TEXT NOT NULL,
    emotion_tag VARCHAR NOT NULL,
    mistake_tag VARCHAR,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_deleted BOOLEAN DEFAULT false,
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (trade_id) REFERENCES trades(id)
);

CREATE INDEX idx_journal_user_id ON trade_journal(user_id);
CREATE INDEX idx_journal_trade_id ON trade_journal(trade_id);

-- Audit Logs
CREATE TABLE IF NOT EXISTS audit_logs (
    id VARCHAR PRIMARY KEY,
    user_id VARCHAR NOT NULL,
    action VARCHAR NOT NULL,
    entity_type VARCHAR NOT NULL,
    entity_id VARCHAR,
    changes JSONB,
    ip_address VARCHAR,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_deleted BOOLEAN DEFAULT false,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE INDEX idx_audit_logs_user_id ON audit_logs(user_id);
CREATE INDEX idx_audit_logs_created_at ON audit_logs(created_at);
CREATE INDEX idx_audit_logs_action ON audit_logs(action);

-- User Preferences
CREATE TABLE IF NOT EXISTS user_preferences (
    id VARCHAR PRIMARY KEY,
    user_id VARCHAR UNIQUE NOT NULL,
    theme VARCHAR DEFAULT 'light',
    beginner_mode BOOLEAN DEFAULT false,
    notifications_enabled BOOLEAN DEFAULT true,
    default_broker VARCHAR,
    default_charges_preset VARCHAR,
    local_only_mode BOOLEAN DEFAULT false,
    data_retention_days INTEGER DEFAULT 365,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE INDEX idx_preferences_user_id ON user_preferences(user_id);
