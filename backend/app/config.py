import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # JWT Settings
    SECRET_KEY = os.getenv("SECRET_KEY", "your-super-secret-key-change-this-in-production-12345")
    ALGORITHM = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 * 7  # 7 days
    
    # Database
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./clothing_store.db")
    
    # Upload
    UPLOAD_DIR = "uploads"
    
    # Create uploads directory if it doesn't exist
    if not os.path.exists(UPLOAD_DIR):
        os.makedirs(UPLOAD_DIR)