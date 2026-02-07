from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import get_current_user
from app.models import TradeJournal, Trade
from app.schemas import TradeJournalCreate, TradeJournalResponse
import uuid

router = APIRouter()

@router.post("", response_model=TradeJournalResponse)
async def create_journal_entry(
    entry: TradeJournalCreate,
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a trade journal entry"""
    
    journal = TradeJournal(
        id=str(uuid.uuid4()),
        user_id=user_id,
        trade_id=entry.trade_id,
        reason=entry.reason,
        emotion_tag=entry.emotion_tag,
        mistake_tag=entry.mistake_tag,
        notes=entry.notes
    )
    
    db.add(journal)
    db.commit()
    db.refresh(journal)
    
    return journal

@router.get("")
async def get_journal(
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 50
):
    """Get user's trade journal"""
    
    entries = db.query(TradeJournal).filter(
        TradeJournal.user_id == user_id,
        TradeJournal.is_deleted == False
    ).order_by(TradeJournal.created_at.desc()).offset(skip).limit(limit).all()
    
    total = db.query(TradeJournal).filter(
        TradeJournal.user_id == user_id,
        TradeJournal.is_deleted == False
    ).count()
    
    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "entries": entries
    }

@router.get("/emotions")
async def get_emotion_insights(
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get emotion vs performance correlation"""
    
    entries = db.query(TradeJournal).filter(
        TradeJournal.user_id == user_id,
        TradeJournal.is_deleted == False
    ).all()
    
    emotion_stats = {}
    
    for entry in entries:
        if entry.emotion_tag not in emotion_stats:
            emotion_stats[entry.emotion_tag] = {
                "count": 0,
                "winning_trades": 0,
                "losing_trades": 0,
                "avg_pnl": 0
            }
        
        emotion_stats[entry.emotion_tag]['count'] += 1
        
        # Get associated trade
        if entry.trade_id:
            trade = db.query(Trade).filter(Trade.id == entry.trade_id).first()
            if trade and trade.is_closed and trade.realized_pnl:
                if trade.realized_pnl > 0:
                    emotion_stats[entry.emotion_tag]['winning_trades'] += 1
                else:
                    emotion_stats[entry.emotion_tag]['losing_trades'] += 1
    
    return {
        "emotion_analysis": emotion_stats
    }

@router.get("/mistakes")
async def get_mistake_patterns(
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get recurring mistake patterns"""
    
    entries = db.query(TradeJournal).filter(
        TradeJournal.user_id == user_id,
        TradeJournal.mistake_tag.isnot(None),
        TradeJournal.is_deleted == False
    ).all()
    
    mistake_patterns = {}
    
    for entry in entries:
        if entry.mistake_tag not in mistake_patterns:
            mistake_patterns[entry.mistake_tag] = {
                "count": 0,
                "avg_loss": 0
            }
        
        mistake_patterns[entry.mistake_tag]['count'] += 1
    
    return {
        "mistake_patterns": mistake_patterns,
        "total_entries_with_mistakes": len(entries)
    }
