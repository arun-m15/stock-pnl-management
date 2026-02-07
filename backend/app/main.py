from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.middleware.httpsredirect import HTTPSRedirectMiddleware
from contextlib import asynccontextmanager

from app.routes import (
    auth_router,
    trades_router,
    positions_router,
    pnl_router,
    charges_router,
    statements_router,
    news_router,
    journal_router,
    analytics_router,
    risk_router
)
from app.core.config import settings
from app.core.database import engine, Base

# Create tables on startup
@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield

app = FastAPI(
    title="Trader's Daily Companion API",
    description="Fintech platform for accurate P&L tracking and trading analytics",
    version="1.0.0",
    lifespan=lifespan
)

# Security middleware
app.add_middleware(TrustedHostMiddleware, allowed_hosts=settings.ALLOWED_HOSTS)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routes
app.include_router(auth_router.router, prefix="/api/v1/auth", tags=["Auth"])
app.include_router(trades_router.router, prefix="/api/v1/trades", tags=["Trades"])
app.include_router(positions_router.router, prefix="/api/v1/positions", tags=["Positions"])
app.include_router(pnl_router.router, prefix="/api/v1/pnl", tags=["P&L"])
app.include_router(charges_router.router, prefix="/api/v1/charges", tags=["Charges"])
app.include_router(statements_router.router, prefix="/api/v1/statements", tags=["Statements"])
app.include_router(news_router.router, prefix="/api/v1/news", tags=["News"])
app.include_router(journal_router.router, prefix="/api/v1/journal", tags=["Journal"])
app.include_router(analytics_router.router, prefix="/api/v1/analytics", tags=["Analytics"])
app.include_router(risk_router.router, prefix="/api/v1/risk", tags=["Risk"])

@app.get("/api/v1/health")
async def health_check():
    return {"status": "healthy", "service": "Trader's Daily Companion"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
