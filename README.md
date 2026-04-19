# MarketPulse — Real-time Stock Market Intelligence Hub

A production-grade data engineering project that ingests live NSE/BSE stock data through Apache Kafka, processes it with Python, warehouses it in PostgreSQL, detects anomalies with ML, and surfaces everything in a real-time website and Power BI dashboard.

![MarketPulse Dashboard](docs/screenshots/homepage.png)

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Data Source | NSE via yfinance |
| Streaming | Apache Kafka + Zookeeper |
| Warehouse | PostgreSQL + TimescaleDB |
| Transforms | SQL Views |
| ML Model | Isolation Forest (scikit-learn) |
| Backend API | FastAPI + SQLAlchemy |
| Frontend | HTML + CSS + JavaScript |
| BI Reports | Power BI Desktop |
| Containers | Docker Compose |

## Project Structure
marketpulse/
├── ingestion/      — live NSE data pipeline
├── kafka/          — Kafka producer and consumer
├── warehouse/      — PostgreSQL star schema
├── ml_model/       — anomaly detection model
├── api/            — FastAPI REST backend
├── frontend/       — 5 page dark themed website
├── powerbi/        — Power BI report and DAX measures
├── airflow/        — pipeline scheduling
├── docker/         — containerisation
└── docs/           — architecture and screenshots

## Features

- Live NSE Nifty 50 stock prices updated every 10 seconds
- Apache Kafka streaming pipeline
- Star schema data warehouse with 31000+ rows of historical data
- ML anomaly detector using Isolation Forest
- FastAPI backend with 6 REST endpoints
- Dark themed website with 5 pages
- Power BI dashboard with 5 report pages and 12 DAX measures

## Quick Start

1. Clone the repo
2. Copy `.env.example` to `.env` and fill in your values
3. Start Kafka: `cd kafka && docker-compose up -d`
4. Install dependencies: `pip install -r requirements.txt`
5. Seed the database: `python warehouse/seed_historical.py`
6. Start the API: `cd api && python -m uvicorn main:app --reload`
7. Open `frontend/index.html` in your browser

## Dashboard Pages

| Page | Description |
|------|-------------|
| Homepage | Live ticker, market summary, stock cards |
| Stock Detail | Price chart with 1M/3M/1Y toggle |
| Sector Heatmap | Color coded gain/loss by sector |
| Stock Screener | Filter by price and change % |
| Anomaly Alerts | ML flagged unusual events |

## Power BI Report Pages

| Page | Description |
|------|-------------|
| Live Ticker | Real-time prices with DAX measures |
| Sector Heatmap | Treemap and bar chart by sector |
| Stock Screener | Interactive slicer filtering |
| Anomaly Alerts | ML alert severity breakdown |
| Historical Trends | 5 year price and volume charts |