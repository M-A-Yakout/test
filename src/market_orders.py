#!/usr/bin/env python3
"""
Market Orders Module for Binance Futures Trading Bot
Usage: python src/market_orders.py SYMBOL SIDE QUANTITY
Example: python src/market_orders.py BTCUSDT BUY 0.01
"""

import sys
import argparse
from binance.exceptions import BinanceAPIException
from binance_client import BinanceFuturesClient
from validators import InputValidator
from logger import bot_logger

class MarketOrderManager:
    def __init__(self):
        self.client = BinanceFuturesClient()
    
    def place_market_order(self, symbol, side, quantity):
        """Place a market order on Binance Futures"""
        try:
            # Validate inputs
            symbol = InputValidator.validate_symbol(symbol)
            side = InputValidator.validate_side(side)
            
            # Get symbol info and validate
            symbol_info = self.client.validate_symbol(symbol)
            quantity, _ = InputValidator.validate_order_filters(symbol_info, quantity)
            
            bot_logger.log_order("MARKET", symbol, side, quantity, status="PLACING")
            
            # Place the market order
            order = self.client.client.futures_create_order(
                symbol=symbol,
                side=side,
                type='MARKET',
                quantity=quantity
            )
            
            bot_logger.log_order(
                "MARKET", 
                symbol, 
                side, 
                quantity, 
                order_id=order['orderId'], 
                status="FILLED"
            )
            
            # Log execution details
            if 'fills' in order:
                for fill in order['fills']:
                    bot_logger.log_execution(
                        order['orderId'],
                        fill['qty'],
                        fill['price'],
                        fill['commission']
                    )
            
            bot_logger.info(f"Market order placed successfully: {order['orderId']}")
            return order
            
        except ValueError as e:
            bot_logger.log_error("VALIDATION_ERROR", str(e))
            raise
        except BinanceAPIException as e:
            bot_logger.log_error("API_ERROR", f"Failed to place market order: {e}")
            raise
        except Exception as e:
            bot_logger.log_error("SYSTEM_ERROR", f"Unexpected error: {e}")
            raise

def main():
    parser = argparse.ArgumentParser(description='Place market orders on Binance Futures')
    parser.add_argument('symbol', help='Trading symbol (e.g., BTCUSDT)')
    parser.add_argument('side', help='Order side (BUY or SELL)')
    parser.add_argument('quantity', type=float, help='Order quantity')
    
    args = parser.parse_args()
    
    try:
        manager = MarketOrderManager()
        order = manager.place_market_order(args.symbol, args.side, args.quantity)
        
        print(f"✅ Market order placed successfully!")
        print(f"Order ID: {order['orderId']}")
        print(f"Symbol: {order['symbol']}")
        print(f"Side: {order['side']}")
        print(f"Quantity: {order['origQty']}")
        print(f"Status: {order['status']}")
        
    except Exception as e:
        print(f"❌ Error placing market order: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()