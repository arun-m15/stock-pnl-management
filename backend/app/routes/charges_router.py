from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import get_current_user
from app.services.charges_engine import ChargesEngine
from app.schemas import ChargesBreakdown, ChargesCalculation

router = APIRouter()

@router.post("/calculate", response_model=ChargesCalculation)
async def calculate_charges(
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db),
    buy_value: float = None,
    sell_value: float = None,
    quantity: int = None,
    buy_price: float = None,
    sell_price: float = None,
    trade_type: str = "holding"
):
    """Calculate charges for a trade"""
    
    # Calculate buy charges
    buy_charges = ChargesEngine.calculate_buy_charges(
        transaction_value=buy_value or (quantity * buy_price),
        trade_type=trade_type,
        quantity=quantity,
        price=buy_price
    )
    
    # Calculate sell charges
    sell_charges = ChargesEngine.calculate_sell_charges(
        transaction_value=sell_value or (quantity * sell_price),
        trade_type=trade_type,
        quantity=quantity,
        price=sell_price
    )
    
    # Calculate P&L
    pnl_result = ChargesEngine.calculate_pnl(
        buy_value=buy_value or (quantity * buy_price),
        buy_charges=buy_charges,
        sell_value=sell_value or (quantity * sell_price),
        sell_charges=sell_charges,
        quantity=quantity
    )
    
    return {
        "buy_value": buy_value or (quantity * buy_price),
        "sell_value": sell_value or (quantity * sell_price),
        "charges_breakdown": {
            "brokerage": buy_charges['brokerage'] + sell_charges['brokerage'],
            "stt": buy_charges['stt'] + sell_charges['stt'],
            "exchange_charges": buy_charges['exchange_charges'] + sell_charges['exchange_charges'],
            "gst": buy_charges['gst'] + sell_charges['gst'],
            "stamp_duty": buy_charges['stamp_duty'] + sell_charges['stamp_duty'],
            "total_charges": pnl_result['total_charges']
        },
        "net_pnl": pnl_result['realized_pnl'],
        "pnl_percent": pnl_result['realized_pnl_percent']
    }

@router.get("/presets")
async def get_charge_presets(
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get saved charge presets for user"""
    
    from app.models import BrokerageCharges
    
    presets = db.query(BrokerageCharges).filter(
        BrokerageCharges.user_id == user_id,
        BrokerageCharges.is_deleted == False
    ).all()
    
    return {
        "presets": presets
    }

@router.post("/presets")
async def save_charge_preset(
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db),
    broker_name: str = None,
    trade_type: str = None,
    brokerage_percent: float = None,
    stt_percent: float = None,
    exchange_charges_percent: float = None,
    gst_rate: float = None,
    stamp_duty_percent: float = None,
    is_default: bool = False
):
    """Save a custom charges preset"""
    
    from app.models import BrokerageCharges
    import uuid
    
    preset = BrokerageCharges(
        id=str(uuid.uuid4()),
        user_id=user_id,
        broker_name=broker_name,
        trade_type=trade_type,
        brokerage_percent=brokerage_percent,
        stt_percent=stt_percent,
        exchange_charges_percent=exchange_charges_percent,
        gst_rate=gst_rate,
        stamp_duty_percent=stamp_duty_percent,
        is_default=is_default
    )
    
    db.add(preset)
    db.commit()
    
    return {"message": "Preset saved successfully", "preset_id": preset.id}
