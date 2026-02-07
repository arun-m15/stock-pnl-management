from decimal import Decimal
from app.core.config import settings

class ChargesEngine:
    """
    Groww-compatible charges calculation engine.
    Handles all charges including brokerage, STT, GST, exchange charges, stamp duty.
    """
    
    @staticmethod
    def calculate_buy_charges(
        transaction_value: float,
        trade_type: str,
        quantity: int,
        price: float,
        custom_charges: dict = None
    ) -> dict:
        """
        Calculate charges for buy transaction.
        
        Args:
            transaction_value: Total value of transaction
            trade_type: "intraday", "holding", "fo", "mf"
            quantity: Number of shares
            price: Price per share
            custom_charges: Override default charges
        
        Returns:
            Dictionary with breakdown of all charges
        """
        
        # Use custom charges or defaults
        brokerage_percent = custom_charges.get('brokerage_percent') if custom_charges else None
        exchange_charges_percent = custom_charges.get('exchange_charges_percent') if custom_charges else None
        gst_rate = custom_charges.get('gst_rate') if custom_charges else None
        stamp_duty_percent = custom_charges.get('stamp_duty_percent') if custom_charges else None
        
        # Apply defaults if not provided
        if not brokerage_percent:
            brokerage_percent = settings.DEFAULT_BROKERAGE_INTRADAY if trade_type == "intraday" else settings.DEFAULT_BROKERAGE_HOLDING
        if not exchange_charges_percent:
            exchange_charges_percent = settings.DEFAULT_EXCHANGE_CHARGES
        if not gst_rate:
            gst_rate = settings.DEFAULT_GST_RATE
        if not stamp_duty_percent:
            stamp_duty_percent = settings.DEFAULT_STAMP_DUTY
        
        # Calculate brokerage
        brokerage = (transaction_value * brokerage_percent) / 100
        
        # Calculate stamp duty
        stamp_duty = (transaction_value * stamp_duty_percent) / 100
        
        # Calculate exchange charges
        exchange_charges = (transaction_value * exchange_charges_percent) / 100
        
        # Calculate GST on brokerage + exchange charges
        gst = ((brokerage + exchange_charges) * gst_rate) / 100
        
        # STT not applicable on buy
        stt = 0.0
        
        total_charges = brokerage + stt + exchange_charges + gst + stamp_duty
        
        return {
            "brokerage": round(brokerage, 2),
            "stt": round(stt, 2),
            "exchange_charges": round(exchange_charges, 2),
            "gst": round(gst, 2),
            "stamp_duty": round(stamp_duty, 2),
            "total_charges": round(total_charges, 2)
        }
    
    @staticmethod
    def calculate_sell_charges(
        transaction_value: float,
        trade_type: str,
        quantity: int,
        price: float,
        custom_charges: dict = None
    ) -> dict:
        """
        Calculate charges for sell transaction (includes STT).
        """
        
        brokerage_percent = custom_charges.get('brokerage_percent') if custom_charges else None
        stt_percent = custom_charges.get('stt_percent') if custom_charges else None
        exchange_charges_percent = custom_charges.get('exchange_charges_percent') if custom_charges else None
        gst_rate = custom_charges.get('gst_rate') if custom_charges else None
        stamp_duty_percent = custom_charges.get('stamp_duty_percent') if custom_charges else None
        
        # Apply defaults
        if not brokerage_percent:
            brokerage_percent = settings.DEFAULT_BROKERAGE_INTRADAY if trade_type == "intraday" else settings.DEFAULT_BROKERAGE_HOLDING
        if not stt_percent:
            stt_percent = settings.DEFAULT_STT
        if not exchange_charges_percent:
            exchange_charges_percent = settings.DEFAULT_EXCHANGE_CHARGES
        if not gst_rate:
            gst_rate = settings.DEFAULT_GST_RATE
        if not stamp_duty_percent:
            stamp_duty_percent = settings.DEFAULT_STAMP_DUTY
        
        # Calculate charges
        brokerage = (transaction_value * brokerage_percent) / 100
        stt = (transaction_value * stt_percent) / 100
        exchange_charges = (transaction_value * exchange_charges_percent) / 100
        stamp_duty = (transaction_value * stamp_duty_percent) / 100
        
        # GST on brokerage + exchange charges
        gst = ((brokerage + exchange_charges) * gst_rate) / 100
        
        total_charges = brokerage + stt + exchange_charges + gst + stamp_duty
        
        return {
            "brokerage": round(brokerage, 2),
            "stt": round(stt, 2),
            "exchange_charges": round(exchange_charges, 2),
            "gst": round(gst, 2),
            "stamp_duty": round(stamp_duty, 2),
            "total_charges": round(total_charges, 2)
        }
    
    @staticmethod
    def calculate_pnl(
        buy_value: float,
        buy_charges: dict,
        sell_value: float,
        sell_charges: dict,
        quantity: int
    ) -> dict:
        """
        Calculate realized P&L from closed trade.
        """
        
        # Total cost of acquisition
        total_buy_cost = buy_value + buy_charges['total_charges']
        
        # Total proceeds from sale
        total_sell_proceeds = sell_value - sell_charges['total_charges']
        
        # Realized P&L
        realized_pnl = total_sell_proceeds - total_buy_cost
        realized_pnl_percent = (realized_pnl / total_buy_cost) * 100 if total_buy_cost > 0 else 0
        
        return {
            "realized_pnl": round(realized_pnl, 2),
            "realized_pnl_percent": round(realized_pnl_percent, 2),
            "total_charges": round(buy_charges['total_charges'] + sell_charges['total_charges'], 2)
        }
    
    @staticmethod
    def calculate_unrealized_pnl(
        quantity: int,
        avg_buy_price: float,
        current_price: float,
        buy_charges_per_unit: float
    ) -> dict:
        """
        Calculate unrealized P&L for open positions.
        """
        
        total_buy_value = quantity * avg_buy_price
        total_charges = quantity * buy_charges_per_unit
        total_cost = total_buy_value + total_charges
        
        current_value = quantity * current_price
        unrealized_pnl = current_value - total_cost
        unrealized_pnl_percent = (unrealized_pnl / total_cost) * 100 if total_cost > 0 else 0
        
        return {
            "unrealized_pnl": round(unrealized_pnl, 2),
            "unrealized_pnl_percent": round(unrealized_pnl_percent, 2),
            "current_value": round(current_value, 2),
            "total_cost": round(total_cost, 2)
        }
