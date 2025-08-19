# NIFTY50 Scalping Bot (MCP-enabled)

Production-grade architecture scaffold with modular agents:
- Data aggregation (1m -> 5m/15m)
- Indicator calc (EMA/PSAR)
- Agents: Trend, Signal, Sentiment, Risk, Execution, Trade Manager
- Zerodha integration (REST/Websocket)
- FastAPI control endpoints

Next steps:
1. Wire Zerodha websocket, build candle aggregator into State
2. Implement PSAR & ATR, and real entry/exit logic
3. Add Redis, Postgres models, and persistence
4. Secure secrets via env (or AWS Secrets Manager)
5. Containerize and deploy (EKS/ECS) in ap-south-1
