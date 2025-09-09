"""
Input validation utilities for trading bot
"""
import re
from decimal import Decimal, ROUND_DOWN
from logger import bot_logger

class InputValidator:
    @staticmethod
    def validate_symbol(symbol):
        """Validate trading symbol format"""
        if not symbol:
            raise ValueError("Symbol cannot be empty")
        
        # Convert to uppercase and remove whitespace
        symbol = symbol.upper().strip()
        
        # Check if symbol matches expected pattern (e.g., BTCUSDT)
        if not re.match(r'^[A-Z]{2,10}USDT$', symbol):
            raise ValueError("Symbol must end with USDT (e.g., BTCUSDT, ETHUSDT)")
        
        return symbol
    
    @staticmethod
    def validate_side(side):
        """Validate order side (BUY/SELL)"""
        if not side:
            raise ValueError("Order side cannot be empty")
        
        side = side.upper().strip()
        
        if side not in ['BUY', 'SELL']:
            raise ValueError("Side must be either 'BUY' or 'SELL'")
        
        return side
    
    @staticmethod
    def validate_quantity(quantity, min_qty=None, max_qty=None, step_size=None):
        """Validate order quantity"""
        try:
            qty = float(quantity)
        except (ValueError, TypeError):
            raise ValueError("Quantity must be a valid number")
        
        if qty <= 0:
            raise ValueError("Quantity must be positive")
        
        # Apply minimum quantity filter
        if min_qty and qty < min_qty:
            raise ValueError(f"Quantity {qty} is below minimum {min_qty}")
        
        # Apply maximum quantity filter
        if max_qty and qty > max_qty:
            raise ValueError(f"Quantity {qty} exceeds maximum {max_qty}")
        
        # Apply step size filter
        if step_size:
            # Round down to nearest step size
            decimal_qty = Decimal(str(qty))
            decimal_step = Decimal(str(step_size))
            rounded_qty = (decimal_qty // decimal_step) * decimal_step
            qty = float(rounded_qty)
        
        return qty
    
    @staticmethod
    def validate_price(price, min_price=None, max_price=None, tick_size=None):
        """Validate order price"""
        try:
            price_val = float(price)
        except (ValueError, TypeError):
            raise ValueError("Price must be a valid number")
        
        if price_val <= 0:
            raise ValueError("Price must be positive")
        
        # Apply minimum price filter
        if min_price and price_val < min_price:
            raise ValueError(f"Price {price_val} is below minimum {min_price}")
        
        # Apply maximum price filter
        if max_price and price_val > max_price:
            raise ValueError(f"Price {price_val} exceeds maximum {max_price}")
        
        # Apply tick size filter
        if tick_size:
            # Round to nearest tick size
            decimal_price = Decimal(str(price_val))
            decimal_tick = Decimal(str(tick_size))
            rounded_price = round(decimal_price / decimal_tick) * decimal_tick
            price_val = float(rounded_price)
        
        return price_val
    
    @staticmethod
    def validate_order_filters(symbol_info, quantity, price=None):
        """Validate order against symbol filters"""
        filters = {f['filterType']: f for f in symbol_info['filters']}
        
        # Validate LOT_SIZE filter
        if 'LOT_SIZE' in filters:
            lot_filter = filters['LOT_SIZE']
            quantity = InputValidator.validate_quantity(
                quantity,
                min_qty=float(lot_filter['minQty']),
                max_qty=float(lot_filter['maxQty']),
                step_size=float(lot_filter['stepSize'])
            )
        
        # Validate PRICE_FILTER if price is provided
        if price and 'PRICE_FILTER' in filters:
            price_filter = filters['PRICE_FILTER']
            price = InputValidator.validate_price(
                price,
                min_price=float(price_filter['minPrice']),
                max_price=float(price_filter['maxPrice']),
                tick_size=float(price_filter['tickSize'])
            )
        
        return quantity, price