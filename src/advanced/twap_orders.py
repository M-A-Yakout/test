#!/usr/bin/env python3
"""
TWAP (Time-Weighted Average Price) Orders Module for Binance Futures Trading Bot
Usage: python src/advanced/twap_orders.py SYMBOL SIDE TOTAL_QUANTITY DURATION_MINUTES
Example: python src/advanced/twap_orders.py BTCUSDT BUY 0.1 60
"""

import sys
import argparse
import time
import threading
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from binance.exceptions import BinanceAPIException
from binance_client import BinanceFuturesClient
from validators import InputValidator
from logger import bot_logger

class TWAPOrderManager:
    def __init__(self):
        self.client = BinanceFuturesClient()
        self.active_twap = False
    
    def execute_twap_order(self, symbol, side, total_quantity, duration_minutes, num_chunks=10):
        """
        Execute TWAP order by splitting total quantity into smaller chunks over time
        """
        try:
            # Validate inputs
            symbol = InputValidator.validate_symbol(symbol)
            side = InputValidator.validate_side(side)
            
            # Get symbol info and validate
            symbol_info = self.client.validate_symbol(symbol)
            total_quantity, _ = InputValidator.validate_order_filters(symbol_info, total_quantity)
            
            # Calculate chunk size and interval
            chunk_size = total_quantity / num_chunks
            interval_seconds = (duration_minutes * 60) / num_chunks
            
            bot_logger.info(f"Starting TWAP order: {total_quantity} {symbol} over {duration_minutes} minutes")
            bot_logger.info(f"Chunk size: {chunk_size}, Interval: {interval_seconds} seconds")
            
            executed_orders = []
            self.active_twap = True
            
            for i in range(num_chunks):
                if not self.active_twap:
                    bot_logger.info("TWAP order cancelled")
                    break
                
                try:
                    # Validate chunk size against filters
                    validated_chunk, _ = InputValidator.validate_order_filters(symbol_info, chunk_size)
                    
                    # Place market order for this chunk
                    bot_logger.log_order("TWAP_CHUNK", symbol, side, validated_chunk, status="PLACING")
                    
                    order = self.client.client.futures_create_order(
                        symbol=symbol,
                        side=side,
                        type='MARKET',
                        quantity=validated_chunk
                    )
                    
                    executed_orders.append(order)
                    
                    bot_logger.log_order(
                        "TWAP_CHUNK", 
                        symbol, 
                        side, 
                        validated_chunk,
                        order_id=order['orderId'], 
                        status="FILLED"
                    )
                    
                    print(f"TWAP Chunk {i+1}/{num_chunks} executed: {order['orderId']}")
                    
                    # Wait for next interval (except for last chunk)
                    if i < num_chunks - 1:
                        time.sleep(interval_seconds)
                        
                except Exception as e:
                    bot_logger.log_error("TWAP_CHUNK_ERROR", f"Failed to execute chunk {i+1}: {e}")
                    print(f"❌ Error executing chunk {i+1}: {e}")
                    continue
            
            bot_logger.info(f"TWAP order completed. Executed {len(executed_orders)} chunks")
            return executed_orders
            
        except ValueError as e:
            bot_logger.log_error("VALIDATION_ERROR", str(e))
            raise
        except BinanceAPIException as e:
            bot_logger.log_error("API_ERROR", f"Failed to execute TWAP order: {e}")
            raise
        except Exception as e:
            bot_logger.log_error("SYSTEM_ERROR", f"Unexpected error: {e}")
            raise
    
    def cancel_twap(self):
        """Cancel ongoing TWAP execution"""
        self.active_twap = False
        bot_logger.info("TWAP cancellation requested")

def main():
    parser = argparse.ArgumentParser(description='Execute TWAP orders on Binance Futures')
    parser.add_argument('symbol', help='Trading symbol (e.g., BTCUSDT)')
    parser.add_argument('side', help='Order side (BUY or SELL)')
    parser.add_argument('total_quantity', type=float, help='Total quantity to execute')
    parser.add_argument('duration_minutes', type=int, help='Duration in minutes')
    parser.add_argument('--chunks', type=int, default=10, help='Number of chunks (default: 10)')
    
    args = parser.parse_args()
    
    try:
        manager = TWAPOrderManager()
        
        print(f"🕐 Starting TWAP execution...")
        print(f"Total Quantity: {args.total_quantity}")
        print(f"Duration: {args.duration_minutes} minutes")
        print(f"Chunks: {args.chunks}")
        print("Press Ctrl+C to cancel early")
        
        orders = manager.execute_twap_order(
            args.symbol, args.side, args.total_quantity, args.duration_minutes, args.chunks
        )
        
        print(f"✅ TWAP execution completed!")
        print(f"Total orders executed: {len(orders)}")
        
        # Calculate average execution price
        if orders:
            total_qty = sum(float(order['executedQty']) for order in orders)
            weighted_price = sum(float(order['avgPrice']) * float(order['executedQty']) for order in orders) / total_qty
            print(f"Average execution price: {weighted_price:.8f}")
        
    except KeyboardInterrupt:
        print("\n🛑 TWAP cancelled by user")
        if 'manager' in locals():
            manager.cancel_twap()
    except Exception as e:
        print(f"❌ Error executing TWAP order: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()