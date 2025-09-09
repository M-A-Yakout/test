"""
Configuration module for Binance Futures Trading Bot
"""
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Binance API Configuration
    BINANCE_API_KEY = os.getenv('BINANCE_API_KEY', '')
    BINANCE_SECRET_KEY = os.getenv('BINANCE_SECRET_KEY', '')
    
    # Trading Configuration
    TESTNET = os.getenv('TESTNET', 'True').lower() == 'true'
    
    # Logging Configuration
    LOG_FILE = 'bot.log'
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    
    # Flask Configuration
    FLASK_HOST = '0.0.0.0'
    FLASK_PORT = 5000
    SECRET_KEY = os.getenv('SECRET_KEY', 'your-secret-key-here')