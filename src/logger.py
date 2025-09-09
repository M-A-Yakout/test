"""
Structured logging module for the trading bot
"""
import logging
import json
from datetime import datetime
from config import Config

class StructuredLogger:
    def __init__(self, name="trading_bot"):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(getattr(logging, Config.LOG_LEVEL))
        
        # Remove existing handlers to avoid duplicates
        for handler in self.logger.handlers[:]:
            self.logger.removeHandler(handler)
        
        # File handler for structured logging
        file_handler = logging.FileHandler(Config.LOG_FILE)
        file_handler.setLevel(logging.INFO)
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        
        # Custom formatter for structured logs
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)
        
        self.logger.addHandler(file_handler)
        self.logger.addHandler(console_handler)
    
    def log_order(self, order_type, symbol, side, quantity, price=None, order_id=None, status="PENDING"):
        """Log order details in structured format"""
        log_data = {
            "timestamp": datetime.utcnow().isoformat(),
            "event_type": "ORDER",
            "order_type": order_type,
            "symbol": symbol,
            "side": side,
            "quantity": quantity,
            "price": price,
            "order_id": order_id,
            "status": status
        }
        self.logger.info(f"ORDER: {json.dumps(log_data)}")
    
    def log_error(self, error_type, message, details=None):
        """Log errors in structured format"""
        log_data = {
            "timestamp": datetime.utcnow().isoformat(),
            "event_type": "ERROR",
            "error_type": error_type,
            "message": message,
            "details": details
        }
        self.logger.error(f"ERROR: {json.dumps(log_data)}")
    
    def log_execution(self, order_id, executed_qty, executed_price, commission=None):
        """Log order execution details"""
        log_data = {
            "timestamp": datetime.utcnow().isoformat(),
            "event_type": "EXECUTION",
            "order_id": order_id,
            "executed_qty": executed_qty,
            "executed_price": executed_price,
            "commission": commission
        }
        self.logger.info(f"EXECUTION: {json.dumps(log_data)}")
    
    def info(self, message):
        """Log general info message"""
        self.logger.info(message)
    
    def warning(self, message):
        """Log warning message"""
        self.logger.warning(message)
    
    def error(self, message):
        """Log error message"""
        self.logger.error(message)

# Global logger instance
bot_logger = StructuredLogger()