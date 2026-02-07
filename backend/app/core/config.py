from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    # App Settings
    APP_NAME: str = "Trader's Daily Companion"
    APP_ENV: str = "development"
    DEBUG: bool = True
    
    # Database
    DATABASE_URL: str = "postgresql://user:password@localhost:5432/traders_companion"
    
    # Security
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    # CORS
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:3001"]
    ALLOWED_HOSTS: List[str] = ["localhost", "127.0.0.1"]
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379"
    
    # External APIs
    NSE_API_URL: str = "https://www.nseindia.com"
    BSE_API_URL: str = "https://www.bseindia.com"
    ALPHAVANTAGE_API_KEY: str = ""
    
    # File Upload
    MAX_UPLOAD_SIZE: int = 5 * 1024 * 1024  # 5MB
    ALLOWED_FILE_TYPES: List[str] = [".pdf", ".csv", ".xlsx", ".xls"]
    UPLOAD_DIR: str = "./uploads"
    
    # Charges (Groww default)
    DEFAULT_BROKERAGE_INTRADAY: float = 0.05  # 0.05%
    DEFAULT_BROKERAGE_HOLDING: float = 0.1   # 0.1%
    DEFAULT_STT: float = 0.025  # 0.025% on sale
    DEFAULT_EXCHANGE_CHARGES: float = 0.00345  # NSE
    DEFAULT_GST_RATE: float = 0.18  # 18%
    DEFAULT_STAMP_DUTY: float = 0.003  # 0.003%
    
    class Config:
        env_file = ".env"

settings = Settings()
