# Trader's Daily Companion - Implementation Guide

## Quick Start

### Prerequisites
- Docker & Docker Compose
- Node.js 18+
- Python 3.11+
- PostgreSQL 15+
- Redis 7+

### Local Development Setup

```bash
# 1. Clone & navigate
git clone <repo>
cd PnL-project

# 2. Setup environment files
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env

# 3. Install Python dependencies
cd backend
pip install -r requirements.txt
cd ..

# 4. Install Node dependencies
cd frontend
npm install
cd ..

# 5. Start services with Docker Compose
docker-compose -f deployment/docker-compose.yml up -d

# 6. Initialize database
docker exec traders-api python database/init.py

# 7. Access applications
echo "Frontend: http://localhost:3000"
echo "Backend: http://localhost:8000"
echo "API Docs: http://localhost:8000/docs"
```

### Testing Trade Workflow

```bash
# 1. Register user
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "trader@example.com",
    "password": "test123",
    "full_name": "Test Trader",
    "phone": "+91-9999999999"
  }'

# 2. Login
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "trader@example.com",
    "password": "test123"
  }'
# Copy access_token from response

# 3. Create trade
curl -X POST http://localhost:8000/api/v1/trades \
  -H "Authorization: Bearer <ACCESS_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{
    "stock_symbol": "TCS",
    "stock_name": "Tata Consultancy Services",
    "action": "buy",
    "trade_type": "intraday",
    "quantity": 10,
    "buy_price": 3500.50,
    "trade_date": "2026-02-07T09:30:00Z"
  }'

# 4. Get today's P&L
curl -X GET http://localhost:8000/api/v1/pnl/today \
  -H "Authorization: Bearer <ACCESS_TOKEN>"

# 5. Get positions
curl -X GET http://localhost:8000/api/v1/positions \
  -H "Authorization: Bearer <ACCESS_TOKEN>"
```

---

## Frontend Setup Details

### Environment Variables (.env)

```env
NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1
NEXT_PUBLIC_APP_ENV=development
```

### Starting Frontend

```bash
cd frontend

# Development mode
npm run dev

# Production build
npm run build
npm start

# Export static (PWA)
npm run export
```

### Key Frontend Features Implemented

#### 1. Trade Entry Form
- **Location:** `src/components/TradeForm.tsx`
- **Features:**
  - Stock symbol input with auto-complete
  - Buy/Sell action selector
  - Quantity & price inputs
  - Trade type selector
  - Auto-fetch market prices
  - <10 second entry time
  - Form validation with error messages

#### 2. Dashboard
- **Location:** `src/pages/dashboard.tsx`
- **Features:**
  - Daily summary card (P&L, charges, capital at risk)
  - Quick navigation links
  - Recent activity
  - Portfolio snapshot

#### 3. Portfolio View
- **Location:** `src/pages/portfolio.tsx`
- **Features:**
  - Open positions table
  - Total invested vs current value
  - Unrealized P&L breakdown
  - Statement uploader integration

#### 4. News Ticker
- **Location:** `src/components/NewsSection.tsx`
- **Features:**
  - Horizontal scrolling flash news
  - Portfolio-related news highlighting
  - Auto-refresh, pause on tap
  - Impact level indicators

#### 5. Charts
- **Location:** `src/components/Charts.tsx`
- **Features:**
  - P&L trend line chart
  - Best/worst performers bar chart
  - Responsive sizing
  - Recharts integration

---

## Backend Setup Details

### Environment Variables (.env)

```env
DATABASE_URL=postgresql://traders_user:traders_secure_password@postgres:5432/traders_companion
REDIS_URL=redis://redis:6379
SECRET_KEY=your-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
APP_ENV=development
DEBUG=true

# Charges (Groww defaults)
DEFAULT_BROKERAGE_INTRADAY=0.05
DEFAULT_BROKERAGE_HOLDING=0.1
DEFAULT_STT=0.025
DEFAULT_EXCHANGE_CHARGES=0.00345
DEFAULT_GST_RATE=0.18
DEFAULT_STAMP_DUTY=0.003
```

### Starting Backend

```bash
cd backend

# Development (auto-reload)
uvicorn app.main:app --reload

# Production
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

### Key Backend Services

#### 1. ChargesEngine (`app/services/charges_engine.py`)
- Calculates buy/sell charges
- Groww-compatible rates
- P&L calculation
- Unrealized P&L tracking

**Example Usage:**
```python
from app.services.charges_engine import ChargesEngine

buy_charges = ChargesEngine.calculate_buy_charges(
    transaction_value=35000,
    trade_type="intraday",
    quantity=10,
    price=3500
)
# Returns: {"brokerage": 175.00, "stt": 0, "exchange_charges": 12.09, "gst": 34.39, "stamp_duty": 10.50, "total_charges": 241.11}
```

#### 2. TradeService (`app/services/trade_service.py`)
- CRUD operations for trades
- Position tracking
- Trade history queries
- Holdings management

**Example Usage:**
```python
from app.services.trade_service import TradeService
from datetime import datetime

trade = TradeService.create_trade(
    db=db,
    user_id=user_id,
    stock_symbol="TCS",
    stock_name="Tata Consultancy Services",
    action=TradeAction.BUY,
    trade_type=TradeType.INTRADAY,
    quantity=10,
    buy_price=3500.50,
    sell_price=None,
    trade_date=datetime.utcnow()
)
```

#### 3. PnLService (`app/services/pnl_service.py`)
- Daily P&L calculations
- Period-based reports
- Broker P&L matching
- Win/loss tracking

**Example Usage:**
```python
from app.services.pnl_service import PnLService

daily_pnl = PnLService.calculate_daily_pnl(
    db=db,
    user_id=user_id,
    date=datetime.utcnow()
)
```

#### 4. StatementParsingService (`app/services/statement_parsing.py`)
- CSV/XLSX/PDF parsing
- Broker format detection
- Trade extraction
- Error handling and validation

**Example Usage:**
```python
from app.services.statement_parsing import StatementParsingService

trades, errors = StatementParsingService.parse_csv_statement(file_content)
valid_trades, validation_errors = StatementParsingService.validate_trades(trades)
```

#### 5. AnalyticsService (`app/services/analytics_service.py`)
- Performance analytics
- Best/worst performers
- Capital allocation
- Win/loss ratio analysis
- Charges impact calculation

### API Routes

All routes are documented with OpenAPI/Swagger:
- Navigate to: `http://localhost:8000/docs`

### Database Initialization

```bash
# Auto-initialize on first run (docker-compose)
# Manual init:
cd backend
python database/init.py
```

### Authentication Flow

1. **Register:**
```
POST /api/v1/auth/register
→ Create user with bcrypt hashed password
```

2. **Login:**
```
POST /api/v1/auth/login
→ Verify password → Issue JWT access & refresh tokens
```

3. **Authenticated Requests:**
```
GET /api/v1/pnl/today
Header: Authorization: Bearer {access_token}
→ Verify JWT → Return user data
```

4. **Token Refresh:**
```
POST /api/v1/auth/refresh
Body: {refresh_token}
→ Issue new access token
```

---

## Database Schema Quick Reference

### Core Tables

**users** - User accounts and credentials
```sql
CREATE TABLE users (
  id UUID PRIMARY KEY,
  email VARCHAR UNIQUE NOT NULL,
  hashed_password VARCHAR NOT NULL,
  full_name VARCHAR NOT NULL,
  is_active BOOLEAN DEFAULT true,
  is_deleted BOOLEAN DEFAULT false,
  created_at TIMESTAMP DEFAULT NOW()
);
```

**trades** - All trade records (immutable)
```sql
CREATE TABLE trades (
  id UUID PRIMARY KEY,
  user_id UUID NOT NULL (FK),
  stock_symbol VARCHAR NOT NULL,
  action VARCHAR NOT NULL, -- 'buy', 'sell'
  trade_type VARCHAR NOT NULL, -- 'intraday', 'holding', 'fo', 'mf'
  quantity INTEGER NOT NULL,
  buy_price NUMERIC NOT NULL,
  sell_price NUMERIC,
  trade_date TIMESTAMP NOT NULL,
  total_charges NUMERIC NOT NULL,
  realized_pnl NUMERIC,
  is_closed BOOLEAN DEFAULT false,
  is_deleted BOOLEAN DEFAULT false (soft delete),
  created_at TIMESTAMP DEFAULT NOW()
);
```

**positions** - Current open positions
```sql
CREATE TABLE positions (
  id UUID PRIMARY KEY,
  user_id UUID NOT NULL (FK),
  stock_symbol VARCHAR NOT NULL,
  quantity INTEGER NOT NULL,
  avg_buy_price NUMERIC NOT NULL,
  current_price NUMERIC NOT NULL,
  unrealized_pnl NUMERIC,
  is_deleted BOOLEAN DEFAULT false
);
```

**pnl_snapshots** - Daily P&L records
```sql
CREATE TABLE pnl_snapshots (
  id UUID PRIMARY KEY,
  user_id UUID NOT NULL (FK),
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
  created_at TIMESTAMP DEFAULT NOW()
);
```

**statements** - Uploaded broker statements
```sql
CREATE TABLE statements (
  id UUID PRIMARY KEY,
  user_id UUID NOT NULL (FK),
  broker_name VARCHAR NOT NULL,
  file_name VARCHAR NOT NULL,
  trades_count INTEGER,
  status VARCHAR, -- 'pending', 'processed', 'error'
  extracted_data JSONB,
  is_deleted BOOLEAN DEFAULT false,
  uploaded_at TIMESTAMP DEFAULT NOW()
);
```

---

## Deployment Guides

### Docker Compose (Local/Staging)

```bash
# Start all services
docker-compose -f deployment/docker-compose.yml up -d

# Stop all services
docker-compose -f deployment/docker-compose.yml down

# View logs
docker-compose -f deployment/docker-compose.yml logs -f

# Execute command in running container
docker-compose exec backend python -c "import app.main"
```

### Kubernetes (Production)

```bash
# Create namespace
kubectl create namespace traders

# Create secrets
kubectl create secret generic traders-secrets \
  --from-literal=database-url='postgresql://...' \
  -n traders

# Deploy
kubectl apply -f deployment/kubernetes.yaml -n traders

# Monitor
kubectl get pods -n traders
kubectl logs -f deployment/traders-backend -n traders
kubectl describe svc traders-backend-service -n traders

# Scale
kubectl scale deployment traders-backend --replicas=5 -n traders

# Rolling update (new image)
kubectl set image deployment/traders-backend \
  backend=traders-backend:v2 -n traders --record
```

### AWS Terraform

```bash
cd deployment

# Initialize
terraform init

# Plan
terraform plan -out=tfplan

# Apply
terraform apply tfplan

# Outputs
terraform output

# Destroy
terraform destroy
```

---

## Testing & Quality Assurance

### Manual Testing Checklist

**Trade Entry Flow:**
- [ ] Register new user
- [ ] Login successfully
- [ ] Add buy trade with quantity & price
- [ ] Add sell trade for same stock
- [ ] Verify charges calculated
- [ ] Check P&L is calculated
- [ ] Verify position is created/updated

**Dashboard:**
- [ ] Daily summary card shows correct totals
- [ ] Realized P&L is accurate
- [ ] Unrealized P&L is accurate
- [ ] Charges breakdown is visible
- [ ] Trade count is correct

**Charges Engine:**
- [ ] Intraday brokerage = 0.05%
- [ ] Holding brokerage = 0.1%
- [ ] STT only on sell = 0.025%
- [ ] GST = 18% on (brokerage + exchange)
- [ ] Total charges match broker statement

**Statement Upload:**
- [ ] CSV file parses correctly
- [ ] XLSX file parses correctly
- [ ] Errors are highlighted
- [ ] Preview shows extracted trades
- [ ] Import creates trades in database

### API Testing (Postman/Insomnia)

Import the collection: `docs/API_COLLECTION.json`

Key test scenarios:
1. Auth flow (register → login → refresh)
2. Trade CRUD (create → read → update → delete)
3. P&L calculations
4. Charges computations
5. Statement parsing

---

## Performance Optimization

### Frontend

**Optimizations Already Implemented:**
- Code splitting with Next.js
- Image optimization
- CSS minification (Tailwind)
- API response caching
- Lazy loading of components

**Further Optimizations:**
```typescript
// Use React.memo for expensive components
export const PnLChart = React.memo(({ data }) => {...});

// Implement pagination for large lists
const [page, setPage] = useState(0);
const items = trades.slice(page * 50, (page + 1) * 50);

// Use SWR for data fetching with caching
import useSWR from 'swr';
const { data, error } = useSWR('/api/v1/pnl/today', fetcher);
```

### Backend

**Optimizations Already Implemented:**
- Database indexes on frequently queried columns
- ORM lazy loading
- Connection pooling (SQLAlchemy)
- Redis caching for sessions
- Rate limiting

**Further Optimizations:**
```python
# Query optimization with select
from sqlalchemy import select

trades = db.query(Trade).filter(Trade.user_id == user_id).options(
    selectinload(Trade.journal),  # Eager load related data
    selectinload(Trade.position)
).all()

# Batch operations
db.bulk_insert_mappings(Trade, trades_data)
db.commit()

# Caching with Redis
from functools import lru_cache
@lru_cache(maxsize=1000)
def get_exchange_rate(symbol):
    ...
```

---

## Monitoring & Debugging

### Backend Logging

```python
import logging

logger = logging.getLogger(__name__)

@router.get("/trades")
async def get_trades(user_id: str = Depends(get_current_user)):
    logger.info(f"Fetching trades for user {user_id}")
    try:
        trades = TradeService.get_user_trades(db, user_id)
        logger.info(f"Retrieved {len(trades)} trades")
        return trades
    except Exception as e:
        logger.error(f"Error fetching trades: {str(e)}")
        raise
```

### Health Checks

```bash
# Backend health
curl http://localhost:8000/api/v1/health

# Database health
curl -X GET http://localhost:8000/api/v1/health \
  --fail && echo "DB OK" || echo "DB FAIL"
```

### Debugging

```bash
# View container logs
docker logs traders-api

# SSH into container
docker exec -it traders-api bash

# Run Python REPL
docker exec -it traders-api python

# Check database
docker exec -it traders-db psql -U traders_user -d traders_companion
```

---

## Maintenance & Updates

### Database Backups

```bash
# Backup PostgreSQL
docker exec traders-db pg_dump -U traders_user -d traders_companion > backup.sql

# Restore
docker exec -i traders-db psql -U traders_user -d traders_companion < backup.sql
```

### Dependencies Updates

```bash
# Python
cd backend
pip install --upgrade -r requirements.txt

# Node
cd frontend
npm update
npm audit fix
```

### Production Deployment Checklist

- [ ] Update .env with production values
- [ ] Run database migrations
- [ ] Build Docker images
- [ ] Push to registry
- [ ] Update Kubernetes/ECS definitions
- [ ] Run smoke tests
- [ ] Monitor error rates
- [ ] Check performance metrics
- [ ] Verify user flows work

---

## Troubleshooting

### Common Issues

**Issue: Database connection failed**
```
Solution: Check DATABASE_URL in .env
docker-compose logs postgres
```

**Issue: Port already in use**
```
Solution: Kill existing process
lsof -i :8000 | grep LISTEN | awk '{print $2}' | xargs kill -9
```

**Issue: Frontend can't reach backend**
```
Solution: Check NEXT_PUBLIC_API_URL in frontend/.env
Should be http://localhost:8000/api/v1 (local) or your server URL (production)
```

**Issue: JWT token expired**
```
Solution: App automatically refreshes token using refresh token
Check localStorage for access_token and refresh_token
```

### Performance Issues

**Slow P&L calculation:**
```python
# Add indexes
db.execute("""
CREATE INDEX idx_trades_user_date 
ON trades(user_id, trade_date DESC)
""")

# Use pagination
trades = db.query(Trade).filter(...).limit(50).offset(skip)
```

---

## Production Readiness Checklist

### Security
- [ ] Change all default passwords
- [ ] Enable HTTPS/TLS
- [ ] Set strong SECRET_KEY
- [ ] Enable WAF (AWS)
- [ ] Configure security groups
- [ ] Enable audit logging

### Performance
- [ ] Configure CDN for frontend
- [ ] Setup Redis caching
- [ ] Optimize database indexes
- [ ] Enable query logging
- [ ] Setup monitoring dashboards

### Reliability
- [ ] Setup automated backups
- [ ] Configure failover
- [ ] Setup health checks
- [ ] Create runbooks
- [ ] Setup alerting
- [ ] Load test before launch

### Compliance
- [ ] Data protection audit
- [ ] Privacy policy in place
- [ ] Terms of service
- [ ] Compliance documentation
- [ ] Incident response plan

This implementation guide provides everything needed to build, deploy, and maintain Trader's Daily Companion in production. Follow the checklist and best practices for a robust, scalable trading platform.
