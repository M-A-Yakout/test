#!/usr/bin/env python3
"""
Grid Trading Orders Module for Binance Futures Trading Bot
Usage: python src/advanced/grid_orders.py SYMBOL QUANTITY LOWER_PRICE UPPER_PRICE GRID_LEVELS
Example: python src/advanced/grid_orders.py BTCUSDT 0.01 44000 46000 5
"""

import sys
import argparse
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from binance.exceptions import BinanceAPIException
from binance_client import BinanceFuturesClient
from validators import InputValidator
from logger import bot_logger

class GridOrderManager:
    def __init__(self):
        self.client = BinanceFuturesClient()
        self.active_grids = {}
    
    def create_grid_orders(self, symbol, quantity, lower_price, upper_price, grid_levels):
        """
        Create grid trading orders between lower_price and upper_price
        """
        try:
            # Validate inputs
            symbol = InputValidator.validate_symbol(symbol)
            
            if grid_levels < 2:
                raise ValueError("Grid levels must be at least 2")
            
            if lower_price >= upper_price:
                raise ValueError("Lower price must be less than upper price")
            
            # Get symbol info and validate
            symbol_info = self.client.validate_symbol(symbol)
            quantity, lower_price = InputValidator.validate_order_filters(symbol_info, quantity, lower_price)
            _, upper_price = InputValidator.validate_order_filters(symbol_info, quantity, upper_price)
            
            # Calculate grid spacing
            price_range = float(upper_price) - float(lower_price)
            price_step = price_range / (grid_levels - 1)
            
            current_price = self.client.get_current_price(symbol)
            
            buy_orders = []
            sell_orders = []
            
            bot_logger.info(f"Creating grid orders for {symbol}: {grid_levels} levels between {lower_price} and {upper_price}")
            
            # Create grid orders
            for i in range(grid_levels):
                grid_price = lower_price + (i * price_step)
                grid_price, _ = InputValidator.validate_order_filters(symbol_info, quantity, grid_price)
                
                try:
                    if grid_price < current_price:
                        # Place buy orders below current price
                        bot_logger.log_order("GRID_BUY", symbol, "BUY", quantity, grid_price, status="PLACING")
                        
                        order = self.client.client.futures_create_order(
                            symbol=symbol,
                            side='BUY',
                            type='LIMIT',
                            timeInForce='GTC',
                            quantity=quantity,
                            price=grid_price
                        )
                        
                        buy_orders.append(order)
                        bot_logger.log_order(
                            "GRID_BUY", 
                            symbol, 
                            "BUY", 
                            quantity, 
                            grid_price,
                            order_id=order['orderId'], 
                            status=order['status']
                        )
                        
                    elif grid_price > current_price:
                        # Place sell orders above current price
                        bot_logger.log_order("GRID_SELL", symbol, "SELL", quantity, grid_price, status="PLACING")
                        
                        order = self.client.client.futures_create_order(
                            symbol=symbol,
                            side='SELL',
                            type='LIMIT',
                            timeInForce='GTC',
                            quantity=quantity,
                            price=grid_price
                        )
                        
                        sell_orders.append(order)
                        bot_logger.log_order(
                            "GRID_SELL", 
                            symbol, 
                            "SELL", 
                            quantity, 
                            grid_price,
                            order_id=order['orderId'], 
                            status=order['status']
                        )
                        
                except Exception as e:
                    bot_logger.log_error("GRID_ORDER_ERROR", f"Failed to place grid order at {grid_price}: {e}")
                    continue
            
            grid_info = {
                'symbol': symbol,
                'buy_orders': buy_orders,
                'sell_orders': sell_orders,
                'lower_price': lower_price,
                'upper_price': upper_price,
                'grid_levels': grid_levels
            }
            
            self.active_grids[symbol] = grid_info
            
            bot_logger.info(f"Grid created: {len(buy_orders)} buy orders, {len(sell_orders)} sell orders")
            return grid_info
            
        except ValueError as e:
            bot_logger.log_error("VALIDATION_ERROR", str(e))
            raise
        except BinanceAPIException as e:
            bot_logger.log_error("API_ERROR", f"Failed to create grid orders: {e}")
            raise
        except Exception as e:
            bot_logger.log_error("SYSTEM_ERROR", f"Unexpected error: {e}")
            raise
    
    def cancel_grid_orders(self, symbol):
        """Cancel all grid orders for a symbol"""
        try:
            symbol = InputValidator.validate_symbol(symbol)
            
            if symbol not in self.active_grids:
                raise ValueError(f"No active grid found for {symbol}")
            
            grid_info = self.active_grids[symbol]
            cancelled_orders = []
            
            # Cancel all buy orders
            for order in grid_info['buy_orders']:
                try:
                    result = self.client.client.futures_cancel_order(
                        symbol=symbol,
                        orderId=order['orderId']
                    )
                    cancelled_orders.append(result)
                except Exception as e:
                    bot_logger.log_error("CANCEL_ERROR", f"Failed to cancel buy order {order['orderId']}: {e}")
            
            # Cancel all sell orders
            for order in grid_info['sell_orders']:
                try:
                    result = self.client.client.futures_cancel_order(
                        symbol=symbol,
                        orderId=order['orderId']
                    )
                    cancelled_orders.append(result)
                except Exception as e:
                    bot_logger.log_error("CANCEL_ERROR", f"Failed to cancel sell order {order['orderId']}: {e}")
            
            del self.active_grids[symbol]
            bot_logger.info(f"Grid orders cancelled for {symbol}: {len(cancelled_orders)} orders")
            return cancelled_orders
            
        except Exception as e:
            bot_logger.log_error("SYSTEM_ERROR", f"Failed to cancel grid orders: {e}")
            raise

def main():
    parser = argparse.ArgumentParser(description='Create grid trading orders on Binance Futures')
    parser.add_argument('symbol', help='Trading symbol (e.g., BTCUSDT)')
    parser.add_argument('quantity', type=float, help='Order quantity per grid level')
    parser.add_argument('lower_price', type=float, help='Lower price boundary')
    parser.add_argument('upper_price', type=float, help='Upper price boundary')
    parser.add_argument('grid_levels', type=int, help='Number of grid levels')
    parser.add_argument('--cancel', action='store_true', help='Cancel existing grid orders')
    
    args = parser.parse_args()
    
    try:
        manager = GridOrderManager()
        
        if args.cancel:
            cancelled = manager.cancel_grid_orders(args.symbol)
            print(f"✅ Grid orders cancelled: {len(cancelled)} orders")
        else:
            current_price = manager.client.get_current_price(args.symbol)
            print(f"Current price: {current_price}")
            
            grid_info = manager.create_grid_orders(
                args.symbol, args.quantity, args.lower_price, args.upper_price, args.grid_levels
            )
            
            print(f"✅ Grid orders created successfully!")
            print(f"Symbol: {grid_info['symbol']}")
            print(f"Price range: {grid_info['lower_price']} - {grid_info['upper_price']}")
            print(f"Grid levels: {grid_info['grid_levels']}")
            print(f"Buy orders: {len(grid_info['buy_orders'])}")
            print(f"Sell orders: {len(grid_info['sell_orders'])}")
            print("\n📋 Order Details:")
            
            for order in grid_info['buy_orders']:
                print(f"  BUY  Order ID: {order['orderId']}, Price: {order['price']}")
            
            for order in grid_info['sell_orders']:
                print(f"  SELL Order ID: {order['orderId']}, Price: {order['price']}")
        
    except Exception as e:
        print(f"❌ Error with grid orders: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()