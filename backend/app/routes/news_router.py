from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import get_current_user
from app.models import News
from datetime import datetime, timedelta

router = APIRouter()

@router.get("/flash")
async def get_flash_news(
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db),
    limit: int = Query(10, ge=1, le=50)
):
    """Get flash news ticker for today"""
    
    today = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    tomorrow = today + timedelta(days=1)
    
    news = db.query(News).filter(
        News.news_type.in_(['flash', 'breaking']),
        News.published_at >= today,
        News.published_at < tomorrow,
        News.is_deleted == False
    ).order_by(News.published_at.desc()).limit(limit).all()
    
    return {
        "news": news,
        "count": len(news)
    }

@router.get("/latest")
async def get_latest_news(
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db),
    limit: int = Query(20, ge=1, le=100)
):
    """Get latest market news"""
    
    news = db.query(News).filter(
        News.is_deleted == False
    ).order_by(News.published_at.desc()).limit(limit).all()
    
    return {
        "news": news,
        "count": len(news)
    }

@router.get("/portfolio-related")
async def get_portfolio_related_news(
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get news related to user's holdings"""
    
    from app.models import Position
    
    # Get user's holdings
    positions = db.query(Position).filter(
        Position.user_id == user_id,
        Position.quantity > 0,
        Position.is_deleted == False
    ).all()
    
    symbols = [p.stock_symbol for p in positions]
    
    if not symbols:
        return {"news": [], "count": 0}
    
    # Get news mentioning these symbols
    news = db.query(News).filter(
        News.is_deleted == False
    ).all()
    
    # Filter news by related symbols
    related_news = []
    for n in news:
        if any(symbol in n.related_symbols for symbol in symbols if n.related_symbols):
            related_news.append(n)
    
    related_news.sort(key=lambda x: x.published_at, reverse=True)
    
    return {
        "news": related_news[:20],
        "count": len(related_news),
        "holdings": [{"symbol": p.stock_symbol, "name": p.stock_name} for p in positions]
    }

@router.get("/history")
async def get_news_history(
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db),
    days: int = Query(7, ge=1, le=30)
):
    """Get news from previous days"""
    
    cutoff_date = datetime.utcnow() - timedelta(days=days)
    
    news = db.query(News).filter(
        News.published_at >= cutoff_date,
        News.is_deleted == False
    ).order_by(News.published_at.desc()).limit(50).all()
    
    return {
        "news": news,
        "count": len(news),
        "period_days": days
    }
