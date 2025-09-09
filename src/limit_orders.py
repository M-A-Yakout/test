#!/usr/bin/env python3
"""
Limit Orders Module for Binance Futures Trading Bot
Usage: python src/limit_orders.py SYMBOL SIDE QUANTITY PRICE
Example: python src/limit_orders.py BTCUSDT BUY 0.01 45000
"""

import sys
import argparse
from binance.exceptions import BinanceAPIException
from binance_client import BinanceFuturesClient
from validators import InputValidator
from logger import bot_logger

class LimitOrderManager:
    def __init__(self):
        self.client = BinanceFuturesClient()
    
    def place_limit_order(self, symbol, side, quantity, price):
        """Place a limit order on Binance Futures"""
        try:
            # Validate inputs
            symbol = InputValidator.validate_symbol(symbol)
            side = InputValidator.validate_side(side)
            
            # Get symbol info and validate
            symbol_info = self.client.validate_symbol(symbol)
            quantity, price = InputValidator.validate_order_filters(symbol_info, quantity, price)
            
            bot_logger.log_order("LIMIT", symbol, side, quantity, price, status="PLACING")
            
            # Place the limit order
            order = self.client.client.futures_create_order(
                symbol=symbol,
                side=side,
                type='LIMIT',
                timeInForce='GTC',  # Good Till Cancelled
                quantity=quantity,
                price=price
            )
            
            bot_logger.log_order(
                "LIMIT", 
                symbol, 
                side, 
                quantity, 
                price,
                order_id=order['orderId'], 
                status=order['status']
            )
            
            bot_logger.info(f"Limit order placed successfully: {order['orderId']}")
            return order
            
        except ValueError as e:
            bot_logger.log_error("VALIDATION_ERROR", str(e))
            raise
        except BinanceAPIException as e:
            bot_logger.log_error("API_ERROR", f"Failed to place limit order: {e}")
            raise
        except Exception as e:
            bot_logger.log_error("SYSTEM_ERROR", f"Unexpected error: {e}")
            raise
    
    def cancel_order(self, symbol, order_id):
        """Cancel a specific order"""
        try:
            symbol = InputValidator.validate_symbol(symbol)
            
            result = self.client.client.futures_cancel_order(
                symbol=symbol,
                orderId=order_id
            )
            
            bot_logger.info(f"Order {order_id} cancelled successfully")
            return result
            
        except BinanceAPIException as e:
            bot_logger.log_error("API_ERROR", f"Failed to cancel order {order_id}: {e}")
            raise
    
    def get_open_orders(self, symbol=None):
        """Get all open orders for a symbol or all symbols"""
        try:
            if symbol:
                symbol = InputValidator.validate_symbol(symbol)
                orders = self.client.client.futures_get_open_orders(symbol=symbol)
            else:
                orders = self.client.client.futures_get_open_orders()
            
            return orders
            
        except BinanceAPIException as e:
            bot_logger.log_error("API_ERROR", f"Failed to get open orders: {e}")
            raise

def main():
    parser = argparse.ArgumentParser(description='Place limit orders on Binance Futures')
    parser.add_argument('symbol', help='Trading symbol (e.g., BTCUSDT)')
    parser.add_argument('side', help='Order side (BUY or SELL)')
    parser.add_argument('quantity', type=float, help='Order quantity')
    parser.add_argument('price', type=float, help='Order price')
    parser.add_argument('--cancel', help='Cancel order by ID instead of placing new order')
    parser.add_argument('--list', action='store_true', help='List open orders for the symbol')
    
    args = parser.parse_args()
    
    try:
        manager = LimitOrderManager()
        
        if args.cancel:
            result = manager.cancel_order(args.symbol, args.cancel)
            print(f"✅ Order {args.cancel} cancelled successfully!")
            print(f"Status: {result['status']}")
            
        elif args.list:
            orders = manager.get_open_orders(args.symbol)
            if orders:
                print(f"📋 Open orders for {args.symbol}:")
                for order in orders:
                    print(f"  Order ID: {order['orderId']}, Side: {order['side']}, "
                          f"Qty: {order['origQty']}, Price: {order['price']}, Status: {order['status']}")
            else:
                print(f"No open orders found for {args.symbol}")
                
        else:
            order = manager.place_limit_order(args.symbol, args.side, args.quantity, args.price)
            
            print(f"✅ Limit order placed successfully!")
            print(f"Order ID: {order['orderId']}")
            print(f"Symbol: {order['symbol']}")
            print(f"Side: {order['side']}")
            print(f"Quantity: {order['origQty']}")
            print(f"Price: {order['price']}")
            print(f"Status: {order['status']}")
        
    except Exception as e:
        print(f"❌ Error with limit order: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()