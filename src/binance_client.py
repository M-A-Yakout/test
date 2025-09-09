"""
Binance Futures API client wrapper
"""
from binance.client import Client
from binance.exceptions import BinanceAPIException
from config import Config
from logger import bot_logger

class BinanceFuturesClient:
    def __init__(self):
        self.api_key = Config.BINANCE_API_KEY
        self.secret_key = Config.BINANCE_SECRET_KEY
        
        if not self.api_key or not self.secret_key:
            bot_logger.error("Binance API credentials not found. Please set BINANCE_API_KEY and BINANCE_SECRET_KEY environment variables.")
            raise ValueError("Missing Binance API credentials")
        
        # Initialize client with testnet if configured
        if Config.TESTNET:
            self.client = Client(
                api_key=self.api_key,
                api_secret=self.secret_key,
                testnet=True
            )
            bot_logger.info("Connected to Binance Futures Testnet")
        else:
            self.client = Client(
                api_key=self.api_key,
                api_secret=self.secret_key
            )
            bot_logger.info("Connected to Binance Futures Mainnet")
    
    def get_account_info(self):
        """Get futures account information"""
        try:
            return self.client.futures_account()
        except BinanceAPIException as e:
            bot_logger.log_error("API_ERROR", f"Failed to get account info: {e}")
            raise
    
    def get_symbol_info(self, symbol):
        """Get symbol information"""
        try:
            exchange_info = self.client.futures_exchange_info()
            for s in exchange_info['symbols']:
                if s['symbol'] == symbol:
                    return s
            return None
        except BinanceAPIException as e:
            bot_logger.log_error("API_ERROR", f"Failed to get symbol info for {symbol}: {e}")
            raise
    
    def get_current_price(self, symbol):
        """Get current price for a symbol"""
        try:
            ticker = self.client.futures_symbol_ticker(symbol=symbol)
            return float(ticker['price'])
        except BinanceAPIException as e:
            bot_logger.log_error("API_ERROR", f"Failed to get price for {symbol}: {e}")
            raise
    
    def validate_symbol(self, symbol):
        """Validate if symbol exists and is tradable"""
        symbol_info = self.get_symbol_info(symbol)
        if not symbol_info:
            raise ValueError(f"Symbol {symbol} not found")
        if symbol_info['status'] != 'TRADING':
            raise ValueError(f"Symbol {symbol} is not currently trading")
        return symbol_info