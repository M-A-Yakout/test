#!/usr/bin/env python3
"""
OCO (One-Cancels-the-Other) Orders Module for Binance Futures Trading Bot
Usage: python src/advanced/oco_orders.py SYMBOL SIDE QUANTITY TAKE_PROFIT_PRICE STOP_LOSS_PRICE
Example: python src/advanced/oco_orders.py BTCUSDT SELL 0.01 46000 44000
"""

import sys
import argparse
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from binance.exceptions import BinanceAPIException
from binance_client import BinanceFuturesClient
from validators import InputValidator
from logger import bot_logger

class OCOOrderManager:
    def __init__(self):
        self.client = BinanceFuturesClient()
    
    def place_oco_order(self, symbol, side, quantity, take_profit_price, stop_loss_price):
        """
        Place OCO orders (Take Profit + Stop Loss)
        Note: Binance Futures doesn't have native OCO, so we simulate with separate orders
        """
        try:
            # Validate inputs
            symbol = InputValidator.validate_symbol(symbol)
            side = InputValidator.validate_side(side)
            
            # Get symbol info and validate
            symbol_info = self.client.validate_symbol(symbol)
            quantity, take_profit_price = InputValidator.validate_order_filters(symbol_info, quantity, take_profit_price)
            _, stop_loss_price = InputValidator.validate_order_filters(symbol_info, quantity, stop_loss_price)
            
            # Determine order sides for TP and SL based on original position
            if side == "BUY":
                # If we bought, we want to sell at TP (higher) and SL (lower)
                tp_side = "SELL"
                sl_side = "SELL"
            else:
                # If we sold, we want to buy at TP (lower) and SL (higher)
                tp_side = "BUY"
                sl_side = "BUY"
            
            orders = []
            
            # Place Take Profit Limit Order
            bot_logger.log_order("OCO_TP", symbol, tp_side, quantity, take_profit_price, status="PLACING")
            
            tp_order = self.client.client.futures_create_order(
                symbol=symbol,
                side=tp_side,
                type='LIMIT',
                timeInForce='GTC',
                quantity=quantity,
                price=take_profit_price
            )
            
            orders.append(tp_order)
            bot_logger.log_order(
                "OCO_TP", 
                symbol, 
                tp_side, 
                quantity, 
                take_profit_price,
                order_id=tp_order['orderId'], 
                status=tp_order['status']
            )
            
            # Place Stop Loss Order
            bot_logger.log_order("OCO_SL", symbol, sl_side, quantity, stop_loss_price, status="PLACING")
            
            sl_order = self.client.client.futures_create_order(
                symbol=symbol,
                side=sl_side,
                type='STOP_MARKET',
                timeInForce='GTC',
                quantity=quantity,
                stopPrice=stop_loss_price
            )
            
            orders.append(sl_order)
            bot_logger.log_order(
                "OCO_SL", 
                symbol, 
                sl_side, 
                quantity, 
                stop_loss_price,
                order_id=sl_order['orderId'], 
                status=sl_order['status']
            )
            
            bot_logger.info(f"OCO orders placed successfully - TP: {tp_order['orderId']}, SL: {sl_order['orderId']}")
            return orders
            
        except ValueError as e:
            bot_logger.log_error("VALIDATION_ERROR", str(e))
            raise
        except BinanceAPIException as e:
            bot_logger.log_error("API_ERROR", f"Failed to place OCO order: {e}")
            raise
        except Exception as e:
            bot_logger.log_error("SYSTEM_ERROR", f"Unexpected error: {e}")
            raise

def main():
    parser = argparse.ArgumentParser(description='Place OCO orders on Binance Futures')
    parser.add_argument('symbol', help='Trading symbol (e.g., BTCUSDT)')
    parser.add_argument('side', help='Original position side (BUY or SELL)')
    parser.add_argument('quantity', type=float, help='Order quantity')
    parser.add_argument('take_profit_price', type=float, help='Take profit price')
    parser.add_argument('stop_loss_price', type=float, help='Stop loss price')
    
    args = parser.parse_args()
    
    try:
        manager = OCOOrderManager()
        orders = manager.place_oco_order(
            args.symbol, args.side, args.quantity, args.take_profit_price, args.stop_loss_price
        )
        
        print(f"✅ OCO orders placed successfully!")
        print(f"Take Profit Order ID: {orders[0]['orderId']} (Price: {orders[0]['price']})")
        print(f"Stop Loss Order ID: {orders[1]['orderId']} (Stop Price: {orders[1]['stopPrice']})")
        print("⚠️  Note: You need to manually cancel the remaining order when one fills")
        
    except Exception as e:
        print(f"❌ Error placing OCO order: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()