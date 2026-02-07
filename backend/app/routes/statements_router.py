from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import get_current_user
from app.services.statement_parsing import StatementParsingService
from app.models import Statement
import uuid
from datetime import datetime

router = APIRouter()

@router.post("/upload")
async def upload_statement(
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db),
    file: UploadFile = File(...),
    broker_name: str = None
):
    """Upload and parse a broker statement"""
    
    # Read file
    file_content = await file.read()
    file_type = file.filename.split('.')[-1] if '.' in file.filename else ''
    
    # Detect broker format
    detected_broker = StatementParsingService.detect_broker_format(file_content, file_type)
    
    # Parse based on file type
    trades = []
    errors = []
    
    if file_type.lower() in ['csv']:
        trades, errors = StatementParsingService.parse_csv_statement(file_content)
    elif file_type.lower() in ['xlsx', 'xls']:
        trades, errors = StatementParsingService.parse_xlsx_statement(file_content)
    elif file_type.lower() in ['pdf']:
        trades, errors = StatementParsingService.parse_pdf_statement(file_content)
    else:
        raise HTTPException(status_code=400, detail="Unsupported file type")
    
    # Validate trades
    valid_trades, validation_errors = StatementParsingService.validate_trades(trades)
    errors.extend(validation_errors)
    
    # Save statement record
    statement = Statement(
        id=str(uuid.uuid4()),
        user_id=user_id,
        broker_name=broker_name or detected_broker,
        file_name=file.filename,
        file_type=file_type,
        uploaded_at=datetime.utcnow(),
        trades_count=len(valid_trades),
        status="pending" if not errors else "error",
        error_message=" | ".join(errors) if errors else None,
        extracted_data={"trades": valid_trades}
    )
    
    db.add(statement)
    db.commit()
    db.refresh(statement)
    
    return {
        "statement_id": statement.id,
        "broker_detected": detected_broker,
        "trades_extracted": len(valid_trades),
        "errors": errors,
        "preview": {
            "trades": valid_trades[:5],
            "total_trades": len(valid_trades)
        }
    }

@router.get("/{statement_id}")
async def get_statement(
    statement_id: str,
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a statement and its extracted data"""
    
    statement = db.query(Statement).filter(
        Statement.id == statement_id,
        Statement.user_id == user_id,
        Statement.is_deleted == False
    ).first()
    
    if not statement:
        raise HTTPException(status_code=404, detail="Statement not found")
    
    return statement

@router.post("/{statement_id}/approve")
async def approve_statement(
    statement_id: str,
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Approve statement and import trades"""
    
    statement = db.query(Statement).filter(
        Statement.id == statement_id,
        Statement.user_id == user_id,
        Statement.is_deleted == False
    ).first()
    
    if not statement:
        raise HTTPException(status_code=404, detail="Statement not found")
    
    # Import trades from extracted data
    from app.services.trade_service import TradeService
    from app.schemas import TradeAction, TradeType
    from datetime import datetime as dt
    
    trades_data = statement.extracted_data.get('trades', [])
    imported_count = 0
    
    for trade_data in trades_data:
        try:
            TradeService.create_trade(
                db=db,
                user_id=user_id,
                stock_symbol=trade_data['stock_symbol'],
                stock_name=trade_data['stock_name'],
                action=TradeAction(trade_data['action']),
                trade_type=TradeType(trade_data['trade_type']),
                quantity=trade_data['quantity'],
                buy_price=trade_data['price'],
                sell_price=None,
                trade_date=dt.fromisoformat(trade_data['trade_date'])
            )
            imported_count += 1
        except Exception as e:
            print(f"Error importing trade: {e}")
            continue
    
    statement.status = "processed"
    statement.processed_at = dt.utcnow()
    db.commit()
    
    return {
        "message": "Statement approved and trades imported",
        "imported_trades": imported_count,
        "total_trades": len(trades_data)
    }

@router.get("")
async def get_user_statements(
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all statements for user"""
    
    statements = db.query(Statement).filter(
        Statement.user_id == user_id,
        Statement.is_deleted == False
    ).order_by(Statement.uploaded_at.desc()).all()
    
    return {
        "statements": statements
    }
