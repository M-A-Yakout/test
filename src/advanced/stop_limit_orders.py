#!/usr/bin/env python3
"""
Stop-Limit Orders Module for Binance Futures Trading Bot
Usage: python src/advanced/stop_limit_orders.py SYMBOL SIDE QUANTITY STOP_PRICE LIMIT_PRICE
Example: python src/advanced/stop_limit_orders.py BTCUSDT SELL 0.01 44000 43500
"""

import sys
import argparse
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from binance.exceptions import BinanceAPIException
from binance_client import BinanceFuturesClient
from validators import InputValidator
from logger import bot_logger

class StopLimitOrderManager:
    def __init__(self):
        self.client = BinanceFuturesClient()
    
    def place_stop_limit_order(self, symbol, side, quantity, stop_price, limit_price):
        """Place a stop-limit order on Binance Futures"""
        try:
            # Validate inputs
            symbol = InputValidator.validate_symbol(symbol)
            side = InputValidator.validate_side(side)
            
            # Get symbol info and validate
            symbol_info = self.client.validate_symbol(symbol)
            quantity, stop_price = InputValidator.validate_order_filters(symbol_info, quantity, stop_price)
            _, limit_price = InputValidator.validate_order_filters(symbol_info, quantity, limit_price)
            
            bot_logger.log_order("STOP_LIMIT", symbol, side, quantity, limit_price, status="PLACING")
            
            # Place the stop-limit order
            order = self.client.client.futures_create_order(
                symbol=symbol,
                side=side,
                type='STOP',
                timeInForce='GTC',
                quantity=quantity,
                price=limit_price,
                stopPrice=stop_price
            )
            
            bot_logger.log_order(
                "STOP_LIMIT", 
                symbol, 
                side, 
                quantity, 
                limit_price,
                order_id=order['orderId'], 
                status=order['status']
            )
            
            bot_logger.info(f"Stop-limit order placed successfully: {order['orderId']}")
            return order
            
        except ValueError as e:
            bot_logger.log_error("VALIDATION_ERROR", str(e))
            raise
        except BinanceAPIException as e:
            bot_logger.log_error("API_ERROR", f"Failed to place stop-limit order: {e}")
            raise
        except Exception as e:
            bot_logger.log_error("SYSTEM_ERROR", f"Unexpected error: {e}")
            raise

def main():
    parser = argparse.ArgumentParser(description='Place stop-limit orders on Binance Futures')
    parser.add_argument('symbol', help='Trading symbol (e.g., BTCUSDT)')
    parser.add_argument('side', help='Order side (BUY or SELL)')
    parser.add_argument('quantity', type=float, help='Order quantity')
    parser.add_argument('stop_price', type=float, help='Stop trigger price')
    parser.add_argument('limit_price', type=float, help='Limit order price')
    
    args = parser.parse_args()
    
    try:
        manager = StopLimitOrderManager()
        order = manager.place_stop_limit_order(
            args.symbol, args.side, args.quantity, args.stop_price, args.limit_price
        )
        
        print(f"✅ Stop-limit order placed successfully!")
        print(f"Order ID: {order['orderId']}")
        print(f"Symbol: {order['symbol']}")
        print(f"Side: {order['side']}")
        print(f"Quantity: {order['origQty']}")
        print(f"Stop Price: {order['stopPrice']}")
        print(f"Limit Price: {order['price']}")
        print(f"Status: {order['status']}")
        
    except Exception as e:
        print(f"❌ Error placing stop-limit order: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()