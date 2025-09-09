"""
Flask Web Interface for Binance Futures Trading Bot
"""
from flask import Flask, render_template, request, jsonify, flash, redirect, url_for
import os
import sys
import json
from datetime import datetime

# Add src directory to path
sys.path.append('src')

from src.market_orders import MarketOrderManager
from src.limit_orders import LimitOrderManager
from src.advanced.stop_limit_orders import StopLimitOrderManager
from src.advanced.oco_orders import OCOOrderManager
from src.advanced.twap_orders import TWAPOrderManager
from src.advanced.grid_orders import GridOrderManager
from src.binance_client import BinanceFuturesClient
from src.config import Config
from src.logger import bot_logger

app = Flask(__name__)
app.secret_key = Config.SECRET_KEY

# Global managers
try:
    binance_client = BinanceFuturesClient()
    market_manager = MarketOrderManager()
    limit_manager = LimitOrderManager()
    stop_limit_manager = StopLimitOrderManager()
    oco_manager = OCOOrderManager()
    twap_manager = TWAPOrderManager()
    grid_manager = GridOrderManager()
    client_available = True
except Exception as e:
    client_available = False
    error_message = str(e)

@app.route('/')
def index():
    """Main dashboard"""
    return render_template('index.html', client_available=client_available)

@app.route('/api/account')
def get_account_info():
    """Get account information"""
    if not client_available:
        return jsonify({'error': 'Binance client not available'}), 500
    
    try:
        account_info = binance_client.get_account_info()
        return jsonify(account_info)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/price/<symbol>')
def get_price(symbol):
    """Get current price for a symbol"""
    if not client_available:
        return jsonify({'error': 'Binance client not available'}), 500
    
    try:
        price = binance_client.get_current_price(symbol.upper())
        return jsonify({'symbol': symbol.upper(), 'price': price})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/orders/market', methods=['POST'])
def place_market_order():
    """Place a market order"""
    if not client_available:
        return jsonify({'error': 'Binance client not available'}), 500
    
    try:
        data = request.get_json()
        symbol = data['symbol']
        side = data['side']
        quantity = float(data['quantity'])
        
        order = market_manager.place_market_order(symbol, side, quantity)
        return jsonify({'success': True, 'order': order})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/orders/limit', methods=['POST'])
def place_limit_order():
    """Place a limit order"""
    if not client_available:
        return jsonify({'error': 'Binance client not available'}), 500
    
    try:
        data = request.get_json()
        symbol = data['symbol']
        side = data['side']
        quantity = float(data['quantity'])
        price = float(data['price'])
        
        order = limit_manager.place_limit_order(symbol, side, quantity, price)
        return jsonify({'success': True, 'order': order})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/orders/stop-limit', methods=['POST'])
def place_stop_limit_order():
    """Place a stop-limit order"""
    if not client_available:
        return jsonify({'error': 'Binance client not available'}), 500
    
    try:
        data = request.get_json()
        symbol = data['symbol']
        side = data['side']
        quantity = float(data['quantity'])
        stop_price = float(data['stop_price'])
        limit_price = float(data['limit_price'])
        
        order = stop_limit_manager.place_stop_limit_order(symbol, side, quantity, stop_price, limit_price)
        return jsonify({'success': True, 'order': order})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/orders/oco', methods=['POST'])
def place_oco_order():
    """Place OCO orders"""
    if not client_available:
        return jsonify({'error': 'Binance client not available'}), 500
    
    try:
        data = request.get_json()
        symbol = data['symbol']
        side = data['side']
        quantity = float(data['quantity'])
        take_profit_price = float(data['take_profit_price'])
        stop_loss_price = float(data['stop_loss_price'])
        
        orders = oco_manager.place_oco_order(symbol, side, quantity, take_profit_price, stop_loss_price)
        return jsonify({'success': True, 'orders': orders})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/orders/open/<symbol>')
def get_open_orders(symbol):
    """Get open orders for a symbol"""
    if not client_available:
        return jsonify({'error': 'Binance client not available'}), 500
    
    try:
        orders = limit_manager.get_open_orders(symbol.upper())
        return jsonify({'orders': orders})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/logs')
def get_logs():
    """Get recent log entries"""
    try:
        if os.path.exists(Config.LOG_FILE):
            with open(Config.LOG_FILE, 'r') as f:
                lines = f.readlines()
                # Return last 50 lines
                return jsonify({'logs': lines[-50:]})
        else:
            return jsonify({'logs': []})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host=Config.FLASK_HOST, port=Config.FLASK_PORT, debug=True)