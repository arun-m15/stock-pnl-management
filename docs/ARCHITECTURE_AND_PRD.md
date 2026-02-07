# Trader's Daily Companion - System Architecture & Documentation

## Table of Contents
1. [Architecture Overview](#architecture-overview)
2. [Database Schema](#database-schema)
3. [API Specifications](#api-specifications)
4. [Security Checklist](#security-checklist)
5. [Deployment Guide](#deployment-guide)
6. [Product Requirements Document](#product-requirements-document)

---

## Architecture Overview

### System Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                         CLIENTS                                 │
│        Web (Next.js) │ Mobile (PWA) │ Desktop                   │
└────────────┬─────────────────────────────────────────────────────┘
             │
             │ HTTPS
             ▼
┌─────────────────────────────────────────────────────────────────┐
│                     CDN / Vercel                                 │
│              (Frontend Distribution)                             │
└────────────┬─────────────────────────────────────────────────────┘
             │
             │ REST API / HTTPS
             ▼
┌─────────────────────────────────────────────────────────────────┐
│                    API LAYER (FastAPI)                           │
├─────────────────────────────────────────────────────────────────┤
│ • Auth Service (JWT)          • P&L Service                      │
│ • Trade Service               • Charges Engine                   │
│ • Position Service            • Analytics Service                │
│ • Statement Parsing           • Risk Service                     │
│ • News Service                • Journal Service                  │
└────────────┬──────────────────────┬──────────────────────┬───────┘
             │                      │                      │
             ▼                      ▼                      ▼
┌──────────────────┐  ┌────────────────────┐  ┌─────────────────┐
│  PostgreSQL DB   │  │  Redis Cache       │  │  External APIs  │
│  (Primary Store) │  │  (Session/Cache)   │  │  (Market Data)  │
└──────────────────┘  └────────────────────┘  └─────────────────┘

DEPLOYMENT:
  • Docker containers (ECS/Kubernetes)
  • Load Balancer (ALB)
  • Auto-scaling groups
  • CloudWatch monitoring
```

### Component Architecture

**Frontend (React/Next.js)**
- Trade entry form (<10 seconds)
- P&L dashboard with charts
- Portfolio & positions view
- Statement upload & preview
- News ticker (horizontal scrolling)
- Trade journal
- Analytics dashboard
- Risk metrics
- Mobile-first responsive design

**Backend (FastAPI)**
- RESTful APIs with JWT authentication
- Business logic services
- Database ORM (SQLAlchemy)
- Async support for high concurrency
- Rate limiting & input validation
- Background jobs (APScheduler)

**Database (PostgreSQL)**
- Immutable trade records
- Full audit trail with soft deletes
- Optimized indexes for queries
- JSONB support for flexible data

**Cache (Redis)**
- Session management
- Rate limiting counters
- Real-time data caching
- Job queue

---

## Database Schema

### Key Tables

#### users
```sql
id (UUID) - Primary key
email (VARCHAR UNIQUE)
phone (VARCHAR UNIQUE)
hashed_password (VARCHAR)
full_name (VARCHAR)
is_active (BOOLEAN)
is_deleted (BOOLEAN) - Soft delete
created_at, updated_at (TIMESTAMP)
```

#### trades
```sql
id (UUID)
user_id (FK to users)
stock_symbol (VARCHAR, indexed)
stock_name (VARCHAR)
action (ENUM: 'buy', 'sell')
trade_type (ENUM: 'intraday', 'holding', 'fo', 'mf')
quantity (INTEGER)
buy_price (NUMERIC)
sell_price (NUMERIC, nullable)
trade_date (TIMESTAMP, indexed)
brokerage, stt, exchange_charges, gst, stamp_duty (NUMERIC)
total_charges (NUMERIC)
realized_pnl (NUMERIC, nullable)
realized_pnl_percent (NUMERIC, nullable)
is_closed (BOOLEAN)
is_deleted (BOOLEAN) - Immutable records
created_at, updated_at
```

#### positions
```sql
id (UUID)
user_id (FK)
stock_symbol (VARCHAR, indexed)
stock_name (VARCHAR)
quantity (INTEGER)
avg_buy_price (NUMERIC)
current_price (NUMERIC)
unrealized_pnl (NUMERIC)
unrealized_pnl_percent (NUMERIC)
total_investment (NUMERIC)
current_value (NUMERIC)
last_updated (TIMESTAMP)
is_deleted (BOOLEAN)
```

#### pnl_snapshots
```sql
id (UUID)
user_id (FK)
snapshot_date (TIMESTAMP, indexed)
realized_pnl, unrealized_pnl, total_pnl (NUMERIC)
total_charges (NUMERIC)
capital_at_risk (NUMERIC)
trades_count, winning_trades, losing_trades (INTEGER)
win_ratio (NUMERIC)
created_at
```

#### statements
```sql
id (UUID)
user_id (FK)
broker_name (VARCHAR)
file_name (VARCHAR)
file_type (VARCHAR)
uploaded_at, processed_at (TIMESTAMP)
trades_count (INTEGER)
status (VARCHAR: 'pending', 'processed', 'error')
error_message (TEXT, nullable)
extracted_data (JSONB)
is_deleted (BOOLEAN)
```

#### trade_journal
```sql
id (UUID)
user_id (FK)
trade_id (FK, nullable)
reason (TEXT)
emotion_tag (VARCHAR)
mistake_tag (VARCHAR, nullable)
notes (TEXT, nullable)
created_at, updated_at
is_deleted (BOOLEAN)
```

#### audit_logs
```sql
id (UUID)
user_id (FK)
action (VARCHAR: 'CREATE', 'UPDATE', 'DELETE')
entity_type (VARCHAR)
entity_id (VARCHAR, nullable)
changes (JSONB)
ip_address (VARCHAR, nullable)
created_at
is_deleted (BOOLEAN)
```

---

## API Specifications

### Authentication Endpoints

#### POST /api/v1/auth/register
**Request:**
```json
{
  "email": "user@example.com",
  "password": "secure_password",
  "full_name": "John Trader",
  "phone": "+91-xxxxxxxxxx"
}
```
**Response:** User object with status 201

#### POST /api/v1/auth/login
**Request:**
```json
{
  "email": "user@example.com",
  "password": "secure_password"
}
```
**Response:** 
```json
{
  "access_token": "jwt_token",
  "refresh_token": "refresh_jwt_token",
  "token_type": "bearer"
}
```

#### GET /api/v1/auth/me
**Headers:** Authorization: Bearer {access_token}
**Response:** Current user object

#### POST /api/v1/auth/refresh
**Request:**
```json
{
  "refresh_token": "refresh_jwt_token"
}
```
**Response:** New access and refresh tokens

---

### Trade Management Endpoints

#### POST /api/v1/trades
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
  "trade_date": "2026-02-07T09:30:00Z"
}
```
**Response:** Trade object with calculated charges

#### GET /api/v1/trades?skip=0&limit=50
**Query Params:**
- skip: offset
- limit: items per page
- trade_type: filter by type
- stock_symbol: filter by symbol
- is_closed: filter by status

#### GET /api/v1/trades/today
**Response:** Array of trades for today

#### PUT /api/v1/trades/{trade_id}
**Request:** Partial trade update
**Response:** Updated trade object

#### DELETE /api/v1/trades/{trade_id}
**Response:** Soft delete confirmation

---

### P&L Endpoints

#### GET /api/v1/pnl/today
**Response:**
```json
{
  "date": "2026-02-07",
  "realized_pnl": 1500.00,
  "unrealized_pnl": 2500.00,
  "total_pnl": 4000.00,
  "total_charges": 150.00,
  "capital_at_risk": 50000.00,
  "trades_count": 5,
  "winning_trades": 3,
  "losing_trades": 2,
  "win_ratio": 60.0
}
```

#### GET /api/v1/pnl/period?days=30
**Response:** Period P&L summary with averages, best/worst days

#### POST /api/v1/pnl/compare
**Request:**
```json
{
  "broker_pnl": 3950.00,
  "start_date": "2026-02-01",
  "end_date": "2026-02-07"
}
```
**Response:** Comparison with match score percentage

---

### Charges Calculation

#### POST /api/v1/charges/calculate
**Request:**
```json
{
  "buy_value": 35000.00,
  "sell_value": 36500.00,
  "quantity": 10,
  "buy_price": 3500,
  "sell_price": 3650,
  "trade_type": "intraday"
}
```
**Response:**
```json
{
  "buy_value": 35000.00,
  "sell_value": 36500.00,
  "charges_breakdown": {
    "brokerage": 175.00,
    "stt": 9.13,
    "exchange_charges": 12.09,
    "gst": 34.39,
    "stamp_duty": 10.50,
    "total_charges": 241.11
  },
  "net_pnl": 1258.89,
  "pnl_percent": 3.59
}
```

---

### Statement Upload

#### POST /api/v1/statements/upload
**Request:** multipart/form-data
```
file: <binary PDF/CSV/XLSX>
broker_name: "groww"
```
**Response:**
```json
{
  "statement_id": "uuid",
  "broker_detected": "groww",
  "trades_extracted": 15,
  "errors": [],
  "preview": {
    "trades": [...],
    "total_trades": 15
  }
}
```

#### POST /api/v1/statements/{statement_id}/approve
**Response:** Import confirmation with count of imported trades

---

### Analytics

#### GET /api/v1/analytics/overview?days=30
**Response:**
```json
{
  "best_worst_performers": {
    "best": [...],
    "worst": [...]
  },
  "charges_impact": {...},
  "capital_allocation": {...},
  "win_loss_analysis": {...},
  "period_days": 30
}
```

#### GET /api/v1/analytics/performers?limit=5
#### GET /api/v1/analytics/charges-impact?days=30
#### GET /api/v1/analytics/capital
#### GET /api/v1/analytics/win-loss?days=30

---

### Risk Management

#### GET /api/v1/risk/metrics
**Response:**
```json
{
  "risk_per_trade_percent": 2.5,
  "capital_exposure_percent": 75.0,
  "max_drawdown_percent": -5.2,
  "concentration_risk": 35.0,
  "over_trading_alert": false,
  "trades_last_7_days": 12,
  "recommended_position_size_percent": 2.0,
  "total_capital_at_risk": 37500.00
}
```

#### GET /api/v1/risk/alerts
**Response:** Array of active risk alerts with severity and recommendations

---

## Security Checklist

### HTTPS & Transport
- [x] All traffic over HTTPS/TLS 1.2+
- [x] HSTS headers enabled
- [x] Certificate pinning for mobile apps
- [x] Strong cipher suites only

### Authentication & Authorization
- [x] JWT with RS256 (asymmetric) or HS256 (symmetric with strong secret)
- [x] Access token expiry: 30 minutes
- [x] Refresh token expiry: 7 days
- [x] Refresh token rotation on use
- [x] Token revocation on logout
- [x] Secure password hashing (bcrypt, min 12 rounds)
- [x] MFA option (future enhancement)

### Database Security
- [x] Encrypted secrets in environment variables
- [x] Encryption at rest (RDS encryption enabled)
- [x] Connection SSL/TLS enforced
- [x] Least privilege DB user permissions
- [x] Regular backups with point-in-time recovery
- [x] Audit logs for all modifications

### API Security
- [x] Input validation (Pydantic models)
- [x] Rate limiting (Redis-based)
- [x] CORS properly configured
- [x] CSRF protection
- [x] SQL injection prevention (ORM usage)
- [x] XSS prevention (Content-Security-Policy headers)
- [x] API versioning (/api/v1/)

### Data Privacy
- [x] Data encryption at rest and in transit
- [x] PII handling compliance (email, phone masked in logs)
- [x] User consent for data processing
- [x] Data deletion on user request (cascade delete)
- [x] No sensitive data in logs
- [x] GDPR compliance

### Infrastructure
- [x] Web Application Firewall (WAF)
- [x] DDoS protection (AWS Shield)
- [x] Regular security audits
- [x] Vulnerability scanning
- [x] Secrets rotation (90 days)
- [x] Principle of least privilege (IAM)
- [x] Network isolation (VPC, Security Groups)

### Monitoring & Logging
- [x] Centralized logging (CloudWatch)
- [x] Security event alerting
- [x] Failed login attempt tracking
- [x] API access logging
- [x] Error monitoring (Sentry)
- [x] Performance monitoring
- [x] Audit trail for all actions

### Code Security
- [x] Dependency vulnerability scanning
- [x] OWASP Top 10 compliance
- [x] Security headers (X-Frame-Options, X-Content-Type-Options, etc.)
- [x] Environment-based configuration (no hardcoded secrets)
- [x] Code review process

---

## Deployment Guide

### Local Development

```bash
# Clone repository
git clone <repo>
cd PnL-project

# Install dependencies
pip install -r backend/requirements.txt
npm install --prefix frontend

# Setup environment
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env

# Start with Docker Compose
docker-compose -f deployment/docker-compose.yml up -d

# Initialize database
docker exec traders-api python database/init.py

# Access applications
# Frontend: http://localhost:3000
# Backend API: http://localhost:8000/api/v1
# API Docs: http://localhost:8000/docs
```

### Docker Build & Run

```bash
# Build containers
docker build -f deployment/Dockerfile.backend -t traders-backend:latest .
docker build -f deployment/Dockerfile.frontend -t traders-frontend:latest .

# Push to registry
docker tag traders-backend:latest <registry>/traders-backend:latest
docker push <registry>/traders-backend:latest

docker tag traders-frontend:latest <registry>/traders-frontend:latest
docker push <registry>/traders-frontend:latest
```

### Kubernetes Deployment

```bash
# Create namespace
kubectl create namespace traders

# Create secrets
kubectl create secret generic traders-secrets \
  --from-literal=database-url='postgresql://user:password@host/db' \
  --from-literal=secret-key='your-secret-key' \
  -n traders

# Deploy
kubectl apply -f deployment/kubernetes.yaml -n traders

# Check status
kubectl get all -n traders

# View logs
kubectl logs -f deployment/traders-backend -n traders
```

### AWS Terraform Deployment

```bash
# Initialize Terraform
cd deployment
terraform init

# Plan deployment
terraform plan -out=tfplan

# Apply configuration
terraform apply tfplan

# Get outputs
terraform output

# Destroy (if needed)
terraform destroy
```

---

## Product Requirements Document (PRD)

### Executive Summary

**Trader's Daily Companion** is a fintech platform designed to help retail traders in India (especially Groww users) accurately track their P&L, reduce trading mistakes, and improve trading discipline. The platform minimizes manual data entry, clearly explains charges vs broker apps, and provides actionable trading insights.

### Problem Statement

**User Pain Points:**
1. Manual trade entry fatigue - tedious, error-prone
2. Confusion between realized vs unrealized P&L
3. Charges don't match broker apps - builds distrust
4. Statement uploads cause errors and data loss
5. Market news is noisy and irrelevant
6. No insights on trading psychology
7. Poor mobile experience
8. Low trust in data security

### Solution Overview

Trader's Daily Companion solves these with:

1. **Smart Trade Entry** - <10 second entry with auto-fetch latest prices
2. **Accurate Charges Engine** - Matches Groww charges exactly (Brokerage, STT, GST, Exchange, Stamp Duty)
3. **Clear P&L Views** - Separate realized vs unrealized, daily summaries
4. **Statement Upload & Parsing** - PDF/CSV/XLSX support with preview & error highlighting
5. **Portfolio-Linked News** - Only relevant market updates based on holdings
6. **Trading Psychology Tracking** - Emotion tags, mistake detection, behavioral insights
7. **Mobile-First Design** - PWA support, thumb-friendly UI, dark/light modes
8. **Enterprise Security** - Fintech-grade encryption, audit logs, compliance

### Target Users

**Primary:** Retail traders in India using Groww
- Age: 20-45
- Tech-savvy
- Trade 3-10 times per day
- Want accurate P&L tracking
- Use mobile 60% of the time

**Secondary:** Other brokers (Zerodha, Angel, etc.)

### Key Features (MVP)

#### Phase 1 - Core (Week 1-2)

1. **User Auth**
   - Email/password registration
   - JWT-based session management
   - Secure logout
   - Optional local-only mode

2. **Trade Entry Form**
   - Stock symbol auto-search
   - Buy/Sell radio buttons
   - Quantity, price inputs
   - Trade type selector (intraday/holding/F&O/MF)
   - Auto-fetch latest market price
   - Reuse last trade values
   - Target: <10 seconds entry

3. **Charges Engine (Groww)**
   - Brokerage: 0.05% (intraday), 0.1% (holding)
   - STT: 0.025% (on sale only)
   - Exchange charges: 0.00345% (NSE)
   - GST: 18% (on brokerage + exchange)
   - Stamp duty: 0.003%
   - Full breakdown in tooltips

4. **P&L Dashboard**
   - Today's P&L (realized + unrealized)
   - Capital at risk
   - Charges paid today
   - Trade count & win ratio
   - Daily summary card

5. **Holdings/Positions**
   - Open positions table
   - Avg buy price, current price
   - Unrealized P&L & %
   - Sorted by P&L impact

#### Phase 2 - Statements & Analytics (Week 3-4)

6. **Statement Upload**
   - PDF/CSV/XLSX support
   - Auto-detect Groww format
   - Preview extracted data
   - Highlight errors
   - Manual correction before import
   - Bulk import trades

7. **Market News**
   - NSE/BSE flash ticker (horizontal scroll)
   - Portfolio-linked news (stocks in holdings)
   - AI summary of impact
   - Pause on tap (toggle auto-scroll)

8. **Analytics Dashboard**
   - Best/worst performing stocks
   - Charges impact on profits (%)
   - Capital allocation pie chart
   - Win vs loss ratio
   - Profit factor

9. **Risk Management**
   - Risk per trade %
   - Capital exposure %
   - Max drawdown
   - Concentration risk
   - Over-trading alerts

10. **Trade Journal**
    - Reason for entry
    - Emotion tags (confident, greedy, fearful, etc.)
    - Mistake tags (over-trading, panic selling, etc.)
    - AI insights: emotion vs performance correlation
    - Behavior improvement tips

### Success Metrics

| Metric | Target | Timeline |
|--------|--------|----------|
| User signup | 1,000 | 3 months |
| Daily active users | 300+ | 6 months |
| P&L match score | 99%+ accuracy | Day 1 |
| Trade entry time | <10 sec average | Day 1 |
| Mobile usage | 65%+ | Month 2 |
| User retention | 60% 30-day | Month 3 |
| Support tickets | <2% of users | Ongoing |
| Uptime | 99.9%+ | Ongoing |

### Monetization Strategy (Future)

1. **Freemium Model**
   - Free: 20 trades/month, basic analytics
   - Pro: $9.99/month - unlimited trades, advanced analytics, API
   - Premium: $29.99/month - portfolio advisory, signal generation

2. **B2B Enterprise**
   - Broker integration (white-label)
   - Wealth management firm licensing

3. **Data Insights** (anonymized, opt-in)
   - Market sentiment indicators
   - Trader behavior patterns

### Technology Stack

| Component | Technology |
|-----------|-----------|
| Frontend | Next.js 14, React 18, Tailwind, Recharts |
| Backend | FastAPI, Python 3.11, SQLAlchemy ORM |
| Database | PostgreSQL 15 (Aurora), Redis 7 |
| Deployment | Docker, Kubernetes, AWS ECS |
| Cloud | AWS (EC2, RDS, ElastiCache, S3, CloudWatch) |
| Monitoring | CloudWatch, Sentry, DataDog |
| CDN | Vercel (frontend), CloudFront (assets) |

### Timeline & Milestones

**MVP (4 weeks)**
- Core trade entry & P&L tracking
- Charges engine accuracy
- Simple dashboard

**Beta Release (8 weeks)**
- Statement upload & parsing
- Analytics & risk dashboard
- Mobile PWA
- 100 beta users

**Public Release (12 weeks)**
- Full feature set
- Groww API integration
- 1,000+ early adopters
- Marketing launch

**Phase 2 (Months 4-6)**
- Advanced AI insights
- Broker API integrations (Zerodha, Angel)
- Mobile app (iOS/Android)
- Wealth management features

### Risks & Mitigation

| Risk | Impact | Mitigation |
|------|--------|-----------|
| Data security breach | Critical | Fintech-grade encryption, regular audits, insurance |
| Incorrect P&L calculation | Critical | Comprehensive testing, broker comparison feature |
| Poor user adoption | High | User research, onboarding optimization, feedback loops |
| Charge calculation mismatch | High | Groww API reverse engineering, edge case handling |
| Scalability issues | Medium | Load testing, auto-scaling, caching strategy |
| Regulatory compliance | High | Legal consultation, privacy by design, audit trails |

### Go-to-Market Strategy

1. **Community Building**
   - Twitter/LinkedIn engagement
   - Reddit finance communities
   - Trader Discord groups
   - Product Hunt launch

2. **Content Marketing**
   - "How to calculate P&L accurately" guide
   - Trading mistake case studies
   - Charges explanation videos
   - Blog on fintech security

3. **Partnerships**
   - Groww ambassador program
   - Finance YouTube channels
   - Trading discord communities
   - Affiliate programs

4. **User Acquisition**
   - Organic SEO (P&L calculator, trading guides)
   - Google Ads ($2-3 CAC target)
   - Referral program (50% margin share)
   - Product Hunt launch

---

## Phase 2 Roadmap (Months 4-12)

### Q2 2026
- [ ] Groww API integration (real-time market prices)
- [ ] Zerodha & Angel Broking support
- [ ] Advanced journal with emotion-based trading signals
- [ ] Weekly performance review AI
- [ ] Portfolio backtesting tool
- [ ] 5,000+ active users

### Q3 2026
- [ ] Native iOS & Android apps
- [ ] Real-time portfolio tracking
- [ ] Advanced options trading support
- [ ] Crypto & international market support
- [ ] Broker API for white-label deployments
- [ ] 15,000+ active users

### Q4 2026
- [ ] AI-powered trade recommendations
- [ ] Wealth advisor integrations
- [ ] Social trading leaderboards
- [ ] Institutional support (HNI accounts)
- [ ] Enterprise compliance reporting
- [ ] 50,000+ active users

---

## Conclusion

Trader's Daily Companion combines cutting-edge fintech with user-centric design to solve real pain points for retail traders. By focusing on accuracy, simplicity, and security, we aim to become the de facto P&L tracking platform for Indian traders.

**Next Steps:**
1. Approve architecture & PRD
2. Begin development sprint
3. Set up staging environment
4. Launch beta testing with 50-100 users
5. Iterate based on feedback
6. Public release in 12 weeks
