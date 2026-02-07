# API Specifications - Complete Reference

## Base URL

```
Development: http://localhost:8000/api/v1
Production: https://api.traders-daily-companion.com/api/v1
```

## Authentication

All protected endpoints require Bearer token in Authorization header:

```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

## Response Format

### Success Response
```json
{
  "status": "success",
  "data": { /* endpoint-specific data */ },
  "timestamp": "2026-02-07T10:30:00Z"
}
```

### Error Response
```json
{
  "status": "error",
  "message": "Invalid credentials",
  "error_code": "AUTH_001",
  "timestamp": "2026-02-07T10:30:00Z"
}
```

---

## 1. Authentication Endpoints

### 1.1 Register User

**POST** `/auth/register`

Create a new user account.

**Request:**
```json
{
  "email": "trader@example.com",
  "password": "SecurePassword123!",
  "full_name": "John Trader",
  "phone": "+91-9999999999"
}
```

**Response:** `201 Created`
```json
{
  "id": "uuid-1234",
  "email": "trader@example.com",
  "full_name": "John Trader",
  "is_active": true,
  "created_at": "2026-02-07T10:30:00Z"
}
```

**Errors:**
- `400 Bad Request` - Invalid email format
- `409 Conflict` - Email already exists

---

### 1.2 Login

**POST** `/auth/login`

Authenticate user and receive tokens.

**Request:**
```json
{
  "email": "trader@example.com",
  "password": "SecurePassword123!"
}
```

**Response:** `200 OK`
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 1800
}
```

**Errors:**
- `401 Unauthorized` - Invalid email/password

---

### 1.3 Get Current User

**GET** `/auth/me`

Get authenticated user information.

**Headers:**
```
Authorization: Bearer <access_token>
```

**Response:** `200 OK`
```json
{
  "id": "uuid-1234",
  "email": "trader@example.com",
  "full_name": "John Trader",
  "phone": "+91-9999999999",
  "is_active": true
}
```

---

### 1.4 Refresh Token

**POST** `/auth/refresh`

Get new access token using refresh token.

**Request:**
```json
{
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

**Response:** `200 OK`
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 1800
}
```

---

## 2. Trade Management Endpoints

### 2.1 Create Trade

**POST** `/trades`

Create a new trade record.

**Request:**
```json
{
  "stock_symbol": "TCS",
  "stock_name": "Tata Consultancy Services",
  "action": "buy",
  "trade_type": "intraday",
  "quantity": 10,
  "buy_price": 3500.50,
  "sell_price": null,
  "trade_date": "2026-02-07T09:30:00Z",
  "broker": "Groww"
}
```

**Response:** `201 Created`
```json
{
  "id": "trade-uuid-001",
  "user_id": "user-uuid-001",
  "stock_symbol": "TCS",
  "stock_name": "Tata Consultancy Services",
  "action": "buy",
  "trade_type": "intraday",
  "quantity": 10,
  "buy_price": 3500.50,
  "buy_charges": {
    "brokerage": 175.00,
    "stt": 0.00,
    "exchange_charges": 12.09,
    "gst": 34.39,
    "stamp_duty": 0.00,
    "total": 221.48
  },
  "is_closed": false,
  "created_at": "2026-02-07T09:30:00Z"
}
```

**Query Parameters:**
- `broker` (optional): Default "Groww"

**Errors:**
- `400 Bad Request` - Invalid symbol or quantity
- `401 Unauthorized` - Not authenticated

---

### 2.2 Get All Trades

**GET** `/trades`

List user's trades with pagination and filters.

**Query Parameters:**
- `skip` (int, default: 0) - Pagination offset
- `limit` (int, default: 50) - Items per page
- `symbol` (string, optional) - Filter by stock symbol
- `trade_type` (string, optional) - Filter by trade type (intraday/holding/fo/mf)
- `action` (string, optional) - Filter by action (buy/sell)
- `is_closed` (boolean, optional) - Filter by closed status

**Response:** `200 OK`
```json
{
  "total": 150,
  "skip": 0,
  "limit": 50,
  "trades": [
    {
      "id": "trade-uuid-001",
      "stock_symbol": "TCS",
      "action": "buy",
      "quantity": 10,
      "buy_price": 3500.50,
      "is_closed": false,
      "created_at": "2026-02-07T09:30:00Z"
    }
  ]
}
```

---

### 2.3 Get Trade Details

**GET** `/trades/{trade_id}`

Get detailed information for a specific trade.

**Response:** `200 OK`
```json
{
  "id": "trade-uuid-001",
  "stock_symbol": "TCS",
  "stock_name": "Tata Consultancy Services",
  "action": "buy",
  "trade_type": "intraday",
  "quantity": 10,
  "buy_price": 3500.50,
  "sell_price": 3550.00,
  "trade_date": "2026-02-07T09:30:00Z",
  "buy_charges": {
    "brokerage": 175.00,
    "total": 221.48
  },
  "sell_charges": {
    "brokerage": 177.50,
    "stt": 44.38,
    "exchange_charges": 12.26,
    "gst": 35.96,
    "stamp_duty": 10.65,
    "total": 280.75
  },
  "realized_pnl": 241.77,
  "is_closed": true,
  "created_at": "2026-02-07T09:30:00Z"
}
```

---

### 2.4 Get Today's Trades

**GET** `/trades/today`

Get all trades created today.

**Response:** `200 OK`
```json
{
  "count": 5,
  "trades": [
    { /* trade objects */ }
  ],
  "summary": {
    "total_trades": 5,
    "winning_trades": 3,
    "losing_trades": 2,
    "profit": 1250.50,
    "loss": -450.00,
    "net_pnl": 800.50
  }
}
```

---

### 2.5 Update Trade

**PUT** `/trades/{trade_id}`

Update an existing trade (e.g., add sell price).

**Request:**
```json
{
  "sell_price": 3550.00,
  "sell_date": "2026-02-07T15:00:00Z"
}
```

**Response:** `200 OK`
```json
{
  "id": "trade-uuid-001",
  "realized_pnl": 241.77,
  "is_closed": true,
  "updated_at": "2026-02-07T15:00:00Z"
}
```

---

### 2.6 Delete Trade

**DELETE** `/trades/{trade_id}`

Soft delete a trade (immutable records).

**Response:** `204 No Content`

---

## 3. Portfolio & Positions Endpoints

### 3.1 Get All Holdings

**GET** `/positions`

Get user's current open positions.

**Query Parameters:**
- `sort_by` (string, optional) - Sort by: "pnl", "quantity", "symbol"
- `order` (string, optional) - Order: "asc", "desc"

**Response:** `200 OK`
```json
{
  "count": 5,
  "total_invested": 175000.00,
  "total_current_value": 182500.00,
  "total_unrealized_pnl": 7500.00,
  "total_return_percent": 4.29,
  "positions": [
    {
      "id": "pos-uuid-001",
      "stock_symbol": "TCS",
      "stock_name": "Tata Consultancy Services",
      "quantity": 10,
      "avg_buy_price": 3500.50,
      "current_price": 3825.00,
      "invested_amount": 35005.00,
      "current_value": 38250.00,
      "unrealized_pnl": 3245.00,
      "return_percent": 9.27,
      "last_updated": "2026-02-07T15:30:00Z"
    }
  ]
}
```

---

### 3.2 Get Position Details

**GET** `/positions/{symbol}`

Get details for a specific stock holding.

**Response:** `200 OK`
```json
{
  "stock_symbol": "TCS",
  "stock_name": "Tata Consultancy Services",
  "quantity": 10,
  "avg_buy_price": 3500.50,
  "current_price": 3825.00,
  "invested_amount": 35005.00,
  "unrealized_pnl": 3245.00,
  "percentage_return": 9.27,
  "trade_history": [
    {
      "trade_date": "2026-02-05T10:00:00Z",
      "action": "buy",
      "quantity": 5,
      "price": 3450.00
    }
  ]
}
```

---

## 4. P&L Endpoints

### 4.1 Get Daily P&L

**GET** `/pnl/today`

Get today's profit & loss summary.

**Response:** `200 OK`
```json
{
  "date": "2026-02-07",
  "realized_pnl": 1250.50,
  "unrealized_pnl": 7500.00,
  "total_pnl": 8750.50,
  "total_charges": 502.23,
  "capital_at_risk": 175000.00,
  "winning_trades": 3,
  "losing_trades": 2,
  "win_ratio": 0.60,
  "trades": [
    {
      "stock_symbol": "TCS",
      "realized_pnl": 241.77,
      "status": "closed"
    }
  ]
}
```

---

### 4.2 Get Period P&L

**GET** `/pnl/period`

Get P&L for a specific date range.

**Query Parameters:**
- `days` (int, default: 30) - Number of days
- `start_date` (string, optional) - ISO format date
- `end_date` (string, optional) - ISO format date

**Response:** `200 OK`
```json
{
  "period": {
    "start_date": "2026-01-08",
    "end_date": "2026-02-07",
    "days": 30
  },
  "summary": {
    "total_realized_pnl": 15000.50,
    "total_unrealized_pnl": 7500.00,
    "total_charges": 2500.00,
    "best_day": {
      "date": "2026-01-15",
      "pnl": 2500.00
    },
    "worst_day": {
      "date": "2026-01-22",
      "pnl": -1200.00
    },
    "winning_days": 20,
    "losing_days": 10
  },
  "daily_breakdown": [
    {
      "date": "2026-02-07",
      "realized_pnl": 1250.50,
      "unrealized_pnl": 500.00,
      "trades": 5
    }
  ]
}
```

---

### 4.3 Compare with Broker Statement

**POST** `/pnl/compare`

Compare user's P&L with broker statement for accuracy verification.

**Request:**
```json
{
  "broker_total_pnl": 14500.00,
  "broker_charges": 2600.00,
  "broker_statement_date": "2026-02-07"
}
```

**Response:** `200 OK`
```json
{
  "user_pnl": 15000.50,
  "broker_pnl": 14500.00,
  "difference": 500.50,
  "difference_percentage": 3.35,
  "match_score": 96.75,
  "user_charges": 2500.00,
  "broker_charges": 2600.00,
  "charge_difference": 100.00,
  "assessment": "Very close match - likely due to dividend adjustments"
}
```

---

## 5. Charges Endpoints

### 5.1 Calculate Charges

**POST** `/charges/calculate`

Calculate charges for a trade before executing.

**Request:**
```json
{
  "transaction_value": 35000.00,
  "trade_type": "intraday",
  "action": "buy",
  "quantity": 10,
  "price": 3500.00,
  "broker_preset": "Groww"
}
```

**Response:** `200 OK`
```json
{
  "transaction_value": 35000.00,
  "charges_breakdown": {
    "brokerage": 175.00,
    "brokerage_percent": 0.05,
    "stt": 0.00,
    "stt_percent": 0.025,
    "exchange_charges": 12.09,
    "exchange_percent": 0.00345,
    "gst": 34.39,
    "gst_percent": 0.18,
    "stamp_duty": 0.00,
    "stamp_duty_percent": 0.003,
    "total_charges": 221.48
  },
  "net_transaction_value": 35221.48,
  "effective_price": 3522.15
}
```

---

### 5.2 Get Saved Charge Presets

**GET** `/charges/presets`

Get user's saved charge calculation presets.

**Response:** `200 OK`
```json
{
  "presets": [
    {
      "id": "preset-001",
      "broker": "Groww",
      "trade_type": "intraday",
      "brokerage_percent": 0.05,
      "stt_percent": 0.025,
      "exchange_percent": 0.00345,
      "gst_percent": 0.18,
      "is_default": true,
      "created_at": "2026-02-07T10:30:00Z"
    }
  ]
}
```

---

### 5.3 Create Charge Preset

**POST** `/charges/presets`

Save a custom charge preset for later use.

**Request:**
```json
{
  "broker": "Zerodha",
  "trade_type": "holding",
  "brokerage_percent": 0.1,
  "stt_percent": 0.025,
  "exchange_percent": 0.00345,
  "gst_percent": 0.18
}
```

**Response:** `201 Created`
```json
{
  "id": "preset-002",
  "broker": "Zerodha",
  "trade_type": "holding",
  "created_at": "2026-02-07T10:30:00Z"
}
```

---

## 6. Statement Upload Endpoints

### 6.1 Upload Statement File

**POST** `/statements/upload`

Upload broker statement (CSV, XLSX, or PDF).

**Request:** (multipart/form-data)
```
file: <binary file>
broker: "Groww"
statement_date: "2026-02-07"
```

**Response:** `200 OK`
```json
{
  "statement_id": "stmt-uuid-001",
  "file_name": "groww_statement_feb2026.csv",
  "broker": "Groww",
  "status": "preview",
  "trades_detected": 15,
  "trades_preview": [
    {
      "row": 1,
      "stock_symbol": "TCS",
      "action": "buy",
      "quantity": 10,
      "price": 3500.50,
      "trade_date": "2026-02-05"
    }
  ],
  "errors": [
    {
      "row": 8,
      "error": "Invalid quantity: 'abc'"
    }
  ],
  "created_at": "2026-02-07T15:00:00Z"
}
```

---

### 6.2 Get Statement

**GET** `/statements/{statement_id}`

Get details of a previously uploaded statement.

**Response:** `200 OK`
```json
{
  "id": "stmt-uuid-001",
  "user_id": "user-uuid-001",
  "file_name": "groww_statement_feb2026.csv",
  "broker": "Groww",
  "status": "processed",
  "trades_count": 15,
  "uploaded_at": "2026-02-07T15:00:00Z",
  "processed_at": "2026-02-07T15:05:00Z"
}
```

---

### 6.3 Approve & Import Statement

**POST** `/statements/{statement_id}/approve`

Import trades from statement into user's account.

**Response:** `200 OK`
```json
{
  "statement_id": "stmt-uuid-001",
  "trades_imported": 15,
  "trades_skipped": 0,
  "status": "completed",
  "imported_at": "2026-02-07T15:10:00Z"
}
```

---

### 6.4 List Statements

**GET** `/statements`

Get all uploaded statements for user.

**Response:** `200 OK`
```json
{
  "count": 5,
  "statements": [
    {
      "id": "stmt-uuid-001",
      "file_name": "groww_statement_feb2026.csv",
      "broker": "Groww",
      "status": "processed",
      "trades_count": 15,
      "uploaded_at": "2026-02-07T15:00:00Z"
    }
  ]
}
```

---

## 7. News Endpoints

### 7.1 Get Flash News

**GET** `/news/flash`

Get latest flash news and market alerts.

**Query Parameters:**
- `limit` (int, default: 20) - Number of items

**Response:** `200 OK`
```json
{
  "news": [
    {
      "id": "news-001",
      "title": "RBI cuts repo rate by 50 bps",
      "content": "Reserve Bank of India...",
      "source": "Reuters",
      "impact_level": "high",
      "related_symbols": ["INDY", "BSESNX"],
      "publish_date": "2026-02-07T15:30:00Z"
    }
  ]
}
```

---

### 7.2 Get Latest News

**GET** `/news/latest`

Get latest market news (general, not portfolio-specific).

**Response:** `200 OK`
```json
{
  "count": 20,
  "news": [ /* news objects */ ]
}
```

---

### 7.3 Get Portfolio-Related News

**GET** `/news/portfolio-related`

Get news specifically related to stocks in user's portfolio.

**Response:** `200 OK`
```json
{
  "news": [
    {
      "id": "news-002",
      "title": "TCS Q4 earnings beat expectations",
      "content": "Tata Consultancy Services...",
      "related_symbols": ["TCS"],
      "impact_level": "high",
      "relevance": "Your holding in TCS",
      "publish_date": "2026-02-07T14:00:00Z"
    }
  ]
}
```

---

### 7.4 Get News History

**GET** `/news/history`

Get news from previous days.

**Query Parameters:**
- `days` (int, default: 7) - Number of days to look back

**Response:** `200 OK`
```json
{
  "period": "7 days",
  "news_count": 45,
  "news": [ /* news objects */ ]
}
```

---

## 8. Trading Journal Endpoints

### 8.1 Create Journal Entry

**POST** `/journal`

Record trade analysis and emotions.

**Request:**
```json
{
  "trade_id": "trade-uuid-001",
  "reason": "Bought TCS on support breakout after RBI rate cut",
  "emotion_tag": "confident",
  "mistake_tag": null,
  "notes": "Good entry point with strong support"
}
```

**Response:** `201 Created`
```json
{
  "id": "journal-uuid-001",
  "trade_id": "trade-uuid-001",
  "reason": "...",
  "emotion_tag": "confident",
  "created_at": "2026-02-07T15:30:00Z"
}
```

---

### 8.2 Get Journal Entries

**GET** `/journal`

Get all trade journal entries.

**Query Parameters:**
- `skip` (int, default: 0)
- `limit` (int, default: 50)
- `emotion_tag` (string, optional) - Filter by emotion

**Response:** `200 OK`
```json
{
  "total": 25,
  "entries": [
    {
      "id": "journal-uuid-001",
      "trade_id": "trade-uuid-001",
      "stock_symbol": "TCS",
      "reason": "...",
      "emotion_tag": "confident",
      "trade_result": "profitable",
      "created_at": "2026-02-07T15:30:00Z"
    }
  ]
}
```

---

### 8.3 Get Emotion Analysis

**GET** `/journal/emotions`

Analyze correlation between emotions and trade outcomes.

**Response:** `200 OK`
```json
{
  "emotion_analysis": {
    "confident": {
      "trades": 10,
      "winning": 8,
      "win_rate": 0.80,
      "avg_profit": 2500.00
    },
    "fearful": {
      "trades": 5,
      "winning": 1,
      "win_rate": 0.20,
      "avg_profit": -1200.00
    },
    "neutral": {
      "trades": 10,
      "winning": 6,
      "win_rate": 0.60,
      "avg_profit": 1500.00
    }
  },
  "insights": [
    "You trade best when confident (80% win rate)",
    "Fearful trades lose 80% of the time",
    "Consider taking more confident trades"
  ]
}
```

---

### 8.4 Get Mistake Patterns

**GET** `/journal/mistakes`

Identify recurring trading mistakes.

**Response:** `200 OK`
```json
{
  "mistakes": {
    "over_trading": {
      "occurrences": 8,
      "avg_loss": -1500.00,
      "pattern": "Trading >10x per day"
    },
    "panic_selling": {
      "occurrences": 3,
      "avg_loss": -800.00,
      "pattern": "Selling within 5 minutes of entry"
    }
  },
  "recommendations": [
    "Limit daily trades to 5 maximum",
    "Hold positions for minimum 15 minutes",
    "Use stop-loss orders to prevent panic"
  ]
}
```

---

## 9. Analytics Endpoints

### 9.1 Get Analytics Overview

**GET** `/analytics/overview`

Comprehensive trading analytics dashboard.

**Query Parameters:**
- `days` (int, default: 30)

**Response:** `200 OK`
```json
{
  "period": {
    "days": 30,
    "start_date": "2026-01-08",
    "end_date": "2026-02-07"
  },
  "performance": {
    "total_trades": 50,
    "winning_trades": 30,
    "losing_trades": 20,
    "win_ratio": 0.60,
    "total_profit": 15000.50,
    "total_loss": -4500.00,
    "net_pnl": 10500.50
  },
  "performers": {
    "best": [
      { "symbol": "TCS", "return_percent": 12.5, "trades": 5 }
    ],
    "worst": [
      { "symbol": "INFY", "return_percent": -3.2, "trades": 3 }
    ]
  },
  "charges_impact": {
    "total_charges": 2500.00,
    "charges_percent_of_profit": 16.67
  },
  "capital": {
    "total_invested": 175000.00,
    "current_value": 182500.00,
    "unrealized_pnl": 7500.00,
    "total_pnl": 18000.50
  }
}
```

---

### 9.2 Get Best/Worst Performers

**GET** `/analytics/performers`

Rank stocks by performance.

**Query Parameters:**
- `limit` (int, default: 5)
- `days` (int, default: 30)

**Response:** `200 OK`
```json
{
  "best_performers": [
    {
      "rank": 1,
      "stock_symbol": "TCS",
      "trades": 5,
      "profit": 4500.00,
      "return_percent": 12.86
    }
  ],
  "worst_performers": [
    {
      "rank": 1,
      "stock_symbol": "INFY",
      "trades": 3,
      "loss": -1200.00,
      "return_percent": -3.21
    }
  ]
}
```

---

### 9.3 Get Charges Impact

**GET** `/analytics/charges-impact`

Analyze how charges affect profitability.

**Response:** `200 OK`
```json
{
  "total_charges": 2500.00,
  "total_profit": 15000.50,
  "charges_as_percent": 16.67,
  "profit_without_charges": 17500.50,
  "charge_breakdown": {
    "brokerage": 1250.00,
    "stt": 625.00,
    "exchange": 300.00,
    "gst": 200.00,
    "stamp_duty": 125.00
  },
  "insights": [
    "Brokerage is your largest cost (50%)",
    "Switch to intraday for lower brokerage on <10K trades",
    "STT costs you ₹625 on short-term trades"
  ]
}
```

---

### 9.4 Get Capital Allocation

**GET** `/analytics/capital`

See how capital is deployed across positions.

**Response:** `200 OK`
```json
{
  "total_capital_deployed": 175000.00,
  "allocation": [
    {
      "stock_symbol": "TCS",
      "invested_amount": 35000.00,
      "percent": 20.0,
      "current_value": 38500.00,
      "unrealized_pnl": 3500.00
    }
  ]
}
```

---

### 9.5 Get Win/Loss Analysis

**GET** `/analytics/win-loss`

Detailed win/loss ratio and metrics.

**Response:** `200 OK`
```json
{
  "total_trades": 50,
  "winning_trades": 30,
  "losing_trades": 20,
  "win_ratio": 0.60,
  "profit_factor": 3.33,
  "avg_win": 500.00,
  "avg_loss": -225.00,
  "best_trade": 5000.00,
  "worst_trade": -2000.00,
  "consecutive_wins": 5,
  "consecutive_losses": 2
}
```

---

## 10. Risk Management Endpoints

### 10.1 Get Risk Metrics

**GET** `/risk/metrics`

Calculate portfolio risk metrics.

**Response:** `200 OK`
```json
{
  "portfolio": {
    "total_value": 182500.00,
    "capital_at_risk": 175000.00,
    "unrealized_pnl": 7500.00
  },
  "risk_metrics": {
    "per_trade_risk": {
      "max_loss_per_trade": 5000.00,
      "risk_percent": 2.85
    },
    "concentration_risk": {
      "largest_position": "TCS",
      "largest_position_percent": 20.0,
      "top_5_percent": 65.0,
      "assessment": "Moderate concentration"
    },
    "exposure": {
      "total_exposed": 175000.00,
      "exposure_percent": 100.0,
      "assessment": "Fully deployed"
    },
    "drawdown": {
      "max_drawdown_percent": 12.5,
      "current_drawdown_percent": 0.0,
      "assessment": "Healthy"
    }
  }
}
```

---

### 10.2 Get Risk Alerts

**GET** `/risk/alerts`

Get active risk alerts and recommendations.

**Response:** `200 OK`
```json
{
  "alerts": [
    {
      "id": "alert-001",
      "type": "concentration",
      "severity": "warning",
      "message": "TCS position exceeds 20% of portfolio",
      "recommendation": "Consider reducing position to <15%",
      "created_at": "2026-02-07T15:30:00Z"
    }
  ]
}
```

---

## Error Codes

| Code | HTTP Status | Message |
|------|-------------|---------|
| AUTH_001 | 401 | Invalid credentials |
| AUTH_002 | 401 | Token expired |
| AUTH_003 | 403 | Insufficient permissions |
| USER_001 | 409 | Email already exists |
| TRADE_001 | 400 | Invalid trade data |
| TRADE_002 | 404 | Trade not found |
| DB_001 | 500 | Database error |
| FILE_001 | 400 | Invalid file format |

---

## Rate Limiting

Rate limits apply per user:
- **Free users**: 100 requests/hour
- **Pro users**: 1000 requests/hour
- **Premium users**: Unlimited

Rate limit info in response headers:
```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 75
X-RateLimit-Reset: 1644232200
```

---

This API specification provides complete documentation for all Trader's Daily Companion endpoints. For interactive testing, visit `/docs` on your backend server to access Swagger UI.
