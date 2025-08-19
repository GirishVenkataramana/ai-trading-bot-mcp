# AI Trading Bot - Streamlit UI

This is a comprehensive Streamlit-based user interface for the AI Trading Bot that provides real-time monitoring, strategy configuration, and trade management capabilities.

## Features

### 🎛️ Main Dashboard
- **Real-time Capital Monitoring**: Live P&L, available cash, position status
- **Live Market Charts**: NIFTY 50 candlestick charts with EMA and PSAR indicators
- **Signal Strength Indicators**: Visual representation of current trading signals
- **Bot Control Panel**: Start/stop bot, emergency controls, connection status
- **Risk Assessment**: Real-time risk metrics and exposure monitoring

### ⚙️ Strategy Configuration
- **Capital Settings**: Configure total trading capital and allocation limits
- **Risk Management**: Set stop loss, target profit, position sizing rules
- **Strategy Selection**: Choose between EMA Pullback, Multi-timeframe, GPT-5 Enhanced modes
- **Timeframe Settings**: Configure primary and secondary analysis timeframes
- **Advanced Parameters**: Fine-tune strategy-specific parameters

### 📊 Trade History & Analytics
- **Comprehensive Trade Log**: Detailed view of all executed trades
- **Performance Metrics**: Win rate, profit factor, drawdown analysis
- **Time-based Analysis**: Performance by hour, day, and session
- **Export Capabilities**: CSV, Excel, and PDF report generation
- **Advanced Filtering**: Filter by date, strategy, profit/loss, symbols

### 🧠 GPT-5 Insights Panel
- **Real-time Market Analysis**: AI-powered market assessment and key level identification
- **Validation History**: Track GPT-5 trade validation accuracy and performance
- **Market Sentiment**: Multi-factor sentiment analysis including news and technical factors
- **Strategy Suggestions**: AI-generated optimization recommendations

## Installation & Setup

### Prerequisites
- Python 3.9+
- Trading bot backend running on localhost:8000
- Required Python packages (see requirements.txt)

### Quick Start

1. **Install Dependencies**:
```bash
pip install streamlit plotly pandas httpx xlsxwriter
```

2. **Run the UI**:
```bash
cd streamlit_ui
streamlit run streamlit_app.py
```

3. **Access the Interface**:
Open your browser and navigate to `http://localhost:8501`

## Usage Guide

### Dashboard Navigation
- Use the sidebar to switch between different sections
- Monitor bot status and connection health in the sidebar
- Access quick controls for starting/stopping the bot

### Strategy Configuration
1. Navigate to "Strategy Configuration" page
2. Set your capital allocation and risk parameters
3. Choose your preferred trading strategy
4. Configure timeframes and session settings
5. Save your configuration

### Monitoring Trades
1. Go to "Trade History" page
2. Use filters to view specific trade periods
3. Analyze performance metrics and charts
4. Export data for external analysis

### AI Insights
1. Visit "GPT-5 Insights" page
2. Review current market analysis
3. Check validation history and accuracy
4. Implement suggested optimizations

## Configuration

### API Endpoints
The UI connects to the following backend endpoints:
- `GET /health` - Health check
- `POST /api/bot/start` - Start trading bot
- `POST /api/bot/stop` - Stop trading bot
- `GET /api/stats/quick` - Quick statistics
- `GET /api/trades/history` - Trade history
- `GET /api/gpt/insights` - GPT-5 insights

### Customization
- Modify `src/utils/api_client.py` to change API endpoints
- Update `src/components/` files to customize UI components
- Adjust styling in the main app file's CSS section

## Architecture

```
streamlit_ui/
├── streamlit_app.py          # Main application entry point
├── src/
│   ├── components/           # UI components
│   │   ├── dashboard.py      # Main dashboard
│   │   ├── strategy_config.py # Strategy configuration
│   │   ├── trade_history.py  # Trade history and analytics
│   │   └── gpt_insights.py   # GPT-5 insights panel
│   └── utils/
│       ├── api_client.py     # Backend API communication
│       └── data_formatting.py # Data formatting utilities
└── README.md
```

## Features in Detail

### Real-time Updates
- Auto-refresh every 30 seconds (configurable)
- Live price updates and chart streaming
- Real-time P&L calculation
- Dynamic signal strength indicators

### Risk Management
- Visual risk exposure indicators
- Real-time drawdown monitoring
- Position size calculations
- Stop loss and target tracking

### Data Export
- CSV export for spreadsheet analysis
- Excel export with formatted tables
- PDF report generation (coming soon)
- Historical data download

### AI Integration
- GPT-5 powered market analysis
- Intelligent strategy suggestions
- Trade validation and confidence scoring
- News sentiment integration

## Security Notes
- The UI connects to localhost by default
- No sensitive credentials are stored in the frontend
- All trading operations require backend authentication
- Emergency stop functionality for risk management

## Troubleshooting

### Common Issues
1. **Connection Failed**: Ensure the trading bot backend is running on port 8000
2. **No Data Displaying**: Check if the database is connected and contains data
3. **Charts Not Loading**: Verify that market data is being received
4. **Export Failures**: Ensure sufficient disk space and write permissions

### Support
- Check backend logs for API errors
- Use browser developer tools to debug frontend issues
- Verify network connectivity between UI and backend

## Future Enhancements
- Real-time WebSocket streaming
- Advanced charting with more indicators
- Mobile-responsive design
- Multi-broker support
- Paper trading mode
- Advanced backtesting interface
