from pydantic import BaseModel
from typing import Optional
from datetime import date, datetime

class StockPrice(BaseModel):
    symbol:     str
    price:      float
    open:       float
    day_high:   float
    day_low:    float
    volume:     int
    change_pct: float
    sector:     str

class OHLCVData(BaseModel):
    symbol:     str
    trade_date: date
    open:       float
    high:       float
    low:        float
    close:      float
    volume:     int
    change_pct: float

class SectorData(BaseModel):
    sector:        str
    trade_date:    date
    avg_change_pct: float
    total_volume:  int
    gainers:       int
    losers:        int

class AlertData(BaseModel):
    symbol:        str
    trade_date:    date
    severity:      str
    anomaly_score: float
    price_change:  float
    volume_zscore: float
    detected_at:   datetime