# 🚀 Binance Futures Trading Bot

A comprehensive CLI-based trading bot for Binance USDT-M Futures with advanced order management capabilities and a modern web interface.

![Python](https://img.shields.io/badge/python-v3.11+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Binance](https://img.shields.io/badge/exchange-Binance%20Futures-yellow.svg)

## ✨ Features

### 📊 Trading Orders
- **Market Orders** - Instant buy/sell at current market price
- **Limit Orders** - Buy/sell at specific price levels
- **Stop-Limit Orders** - Advanced stop-loss and take-profit strategies
- **OCO Orders** - One-Cancels-the-Other order management
- **TWAP Orders** - Time-Weighted Average Price execution
- **Grid Trading** - Automated buy-low/sell-high within price ranges

### 🛡️ Safety & Validation
- **Input Validation** - Comprehensive symbol, quantity, and price validation
- **Error Handling** - Robust exception handling with detailed logging
- **Testnet Support** - Safe testing environment before live trading
- **Structured Logging** - JSON-formatted logs with timestamps

### 🌐 Interfaces
- **CLI Interface** - Command-line scripts for programmatic trading
- **Web Dashboard** - Modern Flask-based web interface with Bootstrap UI
- **Real-time Monitoring** - Live price checking and order status updates

## 🏗️ Project Structure

```
binance-futures-bot/
├── src/                    # Core trading modules
│   ├── market_orders.py    # Market order management
│   ├── limit_orders.py     # Limit order management
│   ├── advanced/           # Advanced trading strategies
│   │   ├── stop_limit_orders.py
│   │   ├── oco_orders.py
│   │   ├── twap_orders.py
│   │   └── grid_orders.py
│   ├── binance_client.py   # Binance API wrapper
│   ├── config.py          # Configuration management
│   ├── logger.py          # Structured logging system
│   └── validators.py      # Input validation utilities
├── templates/             # Flask web templates
├── static/               # Web assets (CSS, JS)
├── app.py               # Flask web application
├── .env.example         # Environment variables template
└── requirements.txt     # Python dependencies
```

## 🚀 Quick Start

### Prerequisites
- Python 3.11 or higher
- Binance account with API access
- API keys with futures trading permissions

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/M-A-Yakout/Trading-Bot.git
   cd Trading-Bot
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env with your Binance API credentials
   ```

4. **Environment Variables**
   ```env
   BINANCE_API_KEY=your_binance_api_key_here
   BINANCE_SECRET_KEY=your_binance_secret_key_here
   TESTNET=True  # Set to False for live trading
   LOG_LEVEL=INFO
   SECRET_KEY=your-secret-key-here
   ```

## 💻 Usage

### CLI Commands

#### Basic Orders
```bash
# Market Order
python src/market_orders.py BTCUSDT BUY 0.01

# Limit Order
python src/limit_orders.py BTCUSDT BUY 0.01 45000

# List open orders
python src/limit_orders.py BTCUSDT BUY 0.01 45000 --list

# Cancel order
python src/limit_orders.py BTCUSDT BUY 0.01 45000 --cancel ORDER_ID
```

#### Advanced Orders
```bash
# Stop-Limit Order
python src/advanced/stop_limit_orders.py BTCUSDT SELL 0.01 44000 43500

# OCO Orders (One-Cancels-the-Other)
python src/advanced/oco_orders.py BTCUSDT SELL 0.01 46000 44000

# TWAP Order (Time-Weighted Average Price)
python src/advanced/twap_orders.py BTCUSDT BUY 0.1 60 --chunks 10

# Grid Trading
python src/advanced/grid_orders.py BTCUSDT 0.01 44000 46000 5
python src/advanced/grid_orders.py BTCUSDT 0.01 44000 46000 5 --cancel
```

### Web Interface

1. **Start the web server**
   ```bash
   python app.py
   ```

2. **Access the dashboard**
   - Open your browser to `http://localhost:5000`
   - Use the tabbed interface for different order types
   - Monitor real-time prices and trading logs

## 📊 Trading Strategies

### Grid Trading
Automated trading strategy that places buy and sell orders at predetermined intervals around a current price.

### TWAP (Time-Weighted Average Price)
Breaks large orders into smaller chunks executed over time to minimize market impact.

### OCO (One-Cancels-the-Other)
Places both take-profit and stop-loss orders simultaneously; when one executes, the other is automatically cancelled.

## 📝 Logging

All trading activities are logged to `bot.log` in structured JSON format:

```json
{
  "timestamp": "2025-09-08T16:00:00.000Z",
  "event_type": "ORDER",
  "order_type": "MARKET",
  "symbol": "BTCUSDT",
  "side": "BUY",
  "quantity": 0.01,
  "order_id": "12345678",
  "status": "FILLED"
}
```

## ⚠️ Risk Management

- **Start with Testnet**: Always test strategies on Binance Testnet first
- **Position Sizing**: Never risk more than you can afford to lose
- **API Security**: Keep your API keys secure and never share them
- **Rate Limits**: Be aware of Binance API rate limits
- **Market Conditions**: Monitor market volatility before automated trading

## 🔧 Configuration

The bot supports both testnet and mainnet environments:

- **Testnet**: Safe environment for testing (recommended)
- **Mainnet**: Live trading with real funds (use with caution)

## 📚 API Reference

### Core Modules

- `BinanceFuturesClient`: Handles all Binance API interactions
- `InputValidator`: Validates trading parameters
- `StructuredLogger`: Manages trading logs
- Order Managers: Handle specific order type logic

## 🤝 Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## ⚖️ Legal Disclaimer

This software is for educational and informational purposes only. Trading cryptocurrencies involves substantial risk and may result in significant financial losses. The authors are not responsible for any financial losses incurred while using this software.

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [python-binance](https://github.com/sammchardy/python-binance) - Binance API wrapper
- [Flask](https://flask.palletsprojects.com/) - Web framework
- [Bootstrap](https://getbootstrap.com/) - UI framework

---

**⚠️ Warning**: Cryptocurrency trading is highly risky. Only trade with funds you can afford to lose. Always test on testnet first.

**📞 Support**: For issues and questions, please open an issue on GitHub.
