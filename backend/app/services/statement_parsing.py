import io
import pandas as pd
from typing import List, Dict, Tuple
from datetime import datetime
import PyPDF2
from app.schemas import TradeCreate

class StatementParsingService:
    """
    Service for parsing broker statements (PDF, CSV, XLSX).
    Supports Groww and other major brokers.
    """
    
    @staticmethod
    def parse_csv_statement(file_content: bytes) -> Tuple[List[Dict], List[str]]:
        """Parse CSV statement and extract trades"""
        
        try:
            df = pd.read_csv(io.BytesIO(file_content))
            errors = []
            
            # Expected columns for Groww-like format
            required_cols = ['Symbol', 'Buy/Sell', 'Quantity', 'Price', 'Date']
            
            missing_cols = [col for col in required_cols if col not in df.columns]
            if missing_cols:
                errors.append(f"Missing columns: {', '.join(missing_cols)}")
                return [], errors
            
            trades = []
            for idx, row in df.iterrows():
                try:
                    trade = {
                        'stock_symbol': str(row.get('Symbol', '')).upper().strip(),
                        'stock_name': str(row.get('Stock Name', '')).strip(),
                        'action': str(row.get('Buy/Sell', '')).lower().strip(),
                        'quantity': int(row.get('Quantity', 0)),
                        'price': float(row.get('Price', 0)),
                        'trade_date': pd.to_datetime(row.get('Date', '')).isoformat(),
                        'trade_type': str(row.get('Type', 'holding')).lower().strip()
                    }
                    
                    # Validate
                    if not all([trade['stock_symbol'], trade['action'], trade['quantity'], trade['price']]):
                        errors.append(f"Row {idx + 2}: Missing required fields")
                        continue
                    
                    trades.append(trade)
                except Exception as e:
                    errors.append(f"Row {idx + 2}: {str(e)}")
            
            return trades, errors
        
        except Exception as e:
            return [], [f"CSV parsing error: {str(e)}"]
    
    @staticmethod
    def parse_xlsx_statement(file_content: bytes) -> Tuple[List[Dict], List[str]]:
        """Parse XLSX statement and extract trades"""
        
        try:
            df = pd.read_excel(io.BytesIO(file_content))
            errors = []
            
            required_cols = ['Symbol', 'Buy/Sell', 'Quantity', 'Price', 'Date']
            missing_cols = [col for col in required_cols if col not in df.columns]
            
            if missing_cols:
                errors.append(f"Missing columns: {', '.join(missing_cols)}")
                return [], errors
            
            trades = []
            for idx, row in df.iterrows():
                try:
                    trade = {
                        'stock_symbol': str(row.get('Symbol', '')).upper().strip(),
                        'stock_name': str(row.get('Stock Name', '')).strip(),
                        'action': str(row.get('Buy/Sell', '')).lower().strip(),
                        'quantity': int(row.get('Quantity', 0)),
                        'price': float(row.get('Price', 0)),
                        'trade_date': pd.to_datetime(row.get('Date', '')).isoformat(),
                        'trade_type': str(row.get('Type', 'holding')).lower().strip()
                    }
                    
                    if not all([trade['stock_symbol'], trade['action'], trade['quantity'], trade['price']]):
                        errors.append(f"Row {idx + 2}: Missing required fields")
                        continue
                    
                    trades.append(trade)
                except Exception as e:
                    errors.append(f"Row {idx + 2}: {str(e)}")
            
            return trades, errors
        
        except Exception as e:
            return [], [f"XLSX parsing error: {str(e)}"]
    
    @staticmethod
    def parse_pdf_statement(file_content: bytes) -> Tuple[List[Dict], List[str]]:
        """Parse PDF statement (requires text extraction)"""
        
        try:
            pdf_reader = PyPDF2.PdfReader(io.BytesIO(file_content))
            text = ""
            
            for page in pdf_reader.pages:
                text += page.extract_text()
            
            # Basic extraction - would need custom logic per broker
            # This is a placeholder
            errors = ["PDF parsing requires broker-specific logic. Manual entry recommended."]
            
            return [], errors
        
        except Exception as e:
            return [], [f"PDF parsing error: {str(e)}"]
    
    @staticmethod
    def validate_trades(trades: List[Dict]) -> Tuple[List[Dict], List[str]]:
        """Validate extracted trades"""
        
        errors = []
        valid_trades = []
        
        for idx, trade in enumerate(trades):
            # Check action
            if trade.get('action') not in ['buy', 'sell']:
                errors.append(f"Trade {idx + 1}: Invalid action '{trade.get('action')}'")
                continue
            
            # Check quantity
            if not isinstance(trade.get('quantity'), (int, float)) or trade.get('quantity') <= 0:
                errors.append(f"Trade {idx + 1}: Invalid quantity '{trade.get('quantity')}'")
                continue
            
            # Check price
            if not isinstance(trade.get('price'), (int, float)) or trade.get('price') <= 0:
                errors.append(f"Trade {idx + 1}: Invalid price '{trade.get('price')}'")
                continue
            
            valid_trades.append(trade)
        
        return valid_trades, errors
    
    @staticmethod
    def detect_broker_format(file_content: bytes, file_type: str) -> str:
        """Detect which broker format the statement is in"""
        
        try:
            if file_type.lower() in ['.csv', 'csv']:
                df = pd.read_csv(io.BytesIO(file_content))
            elif file_type.lower() in ['.xlsx', '.xls', 'xlsx', 'xls']:
                df = pd.read_excel(io.BytesIO(file_content))
            else:
                return "unknown"
            
            columns = df.columns.tolist()
            
            # Detect Groww format
            if all(col in columns for col in ['Symbol', 'Buy/Sell', 'Quantity', 'Price']):
                return "groww"
            
            # Add other broker detections
            
            return "generic"
        
        except:
            return "unknown"
