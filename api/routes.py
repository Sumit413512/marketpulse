from fastapi import APIRouter
from sqlalchemy import text
from database import SessionLocal
import math

router = APIRouter()

def get_db():
    return SessionLocal()

def clean(val):
    if val is None:
        return 0
    try:
        f = float(val)
        if math.isnan(f) or math.isinf(f):
            return 0
        return f
    except:
        return str(val)

def clean_row(row):
    result = {}
    for key, val in dict(row._mapping).items():
        if isinstance(val, float):
            result[key] = clean(val)
        else:
            result[key] = val
    return result

@router.get("/api/stocks")
def get_all_stocks():
    db = get_db()
    try:
        result = db.execute(text("""
            SELECT DISTINCT ON (symbol)
                symbol, price, open, day_high, day_low,
                volume, change_pct, sector, timestamp
            FROM raw_ticks
            ORDER BY symbol, timestamp DESC
        """))
        rows = result.fetchall()
        return [clean_row(r) for r in rows]
    except Exception as e:
        return {"error": str(e)}
    finally:
        db.close()

@router.get("/api/stock/{symbol}")
def get_stock_history(symbol: str, range: str = "1M"):
    db = get_db()
    try:
        days = {"1D": 1, "1W": 7, "1M": 30, "3M": 90, "1Y": 365}.get(range, 30)
        result = db.execute(text("""
            SELECT symbol, trade_date, open, high, low, close, volume, change_pct
            FROM mart_daily_ohlcv
            WHERE symbol = :symbol
            ORDER BY trade_date DESC
            LIMIT :days
        """), {"symbol": symbol.upper(), "days": days})
        rows = result.fetchall()
        data = [clean_row(r) for r in rows]
        data.reverse()
        return data
    except Exception as e:
        return {"error": str(e)}
    finally:
        db.close()

@router.get("/api/sectors")
def get_sectors():
    db = get_db()
    try:
        result = db.execute(text("""
            SELECT sector, trade_date, avg_change_pct,
                   total_volume, gainers, losers
            FROM vw_sector_returns
            WHERE trade_date = (
                SELECT MAX(trade_date) FROM vw_sector_returns
            )
            ORDER BY avg_change_pct DESC
        """))
        rows = result.fetchall()
        return [clean_row(r) for r in rows]
    except Exception as e:
        return {"error": str(e)}
    finally:
        db.close()

@router.get("/api/screener")
def get_screener(
    min_change: float = -100,
    max_change: float = 100,
    min_price:  float = 0,
    max_price:  float = 99999
):
    db = get_db()
    try:
        result = db.execute(text("""
            SELECT symbol, trade_date, open, high, low, close,
                   volume, change_pct
            FROM mart_daily_ohlcv
            WHERE trade_date = (
                SELECT MAX(trade_date) FROM mart_daily_ohlcv
            )
              AND change_pct BETWEEN :min_change AND :max_change
              AND close BETWEEN :min_price AND :max_price
            ORDER BY change_pct DESC
        """), {
            "min_change": min_change,
            "max_change": max_change,
            "min_price":  min_price,
            "max_price":  max_price
        })
        rows = result.fetchall()
        return [clean_row(r) for r in rows]
    except Exception as e:
        return {"error": str(e)}
    finally:
        db.close()

@router.get("/api/anomalies")
def get_anomalies():
    db = get_db()
    try:
        result = db.execute(text("""
            SELECT symbol, trade_date, severity,
                   anomaly_score, price_change,
                   volume_zscore, detected_at
            FROM alerts
            ORDER BY detected_at DESC
            LIMIT 50
        """))
        rows = result.fetchall()
        return [clean_row(r) for r in rows]
    except Exception as e:
        return {"error": str(e)}
    finally:
        db.close()

@router.get("/api/top-movers")
def get_top_movers():
    db = get_db()
    try:
        result = db.execute(text("""
            SELECT symbol, close as price, change_pct
            FROM mart_daily_ohlcv
            WHERE trade_date = (
                SELECT MAX(trade_date) FROM mart_daily_ohlcv
            )
            ORDER BY change_pct DESC
        """))
        rows = result.fetchall()
        data = [clean_row(r) for r in rows]
        gainers = [r for r in data if float(r["change_pct"]) > 0][:5]
        losers  = sorted(
            [r for r in data if float(r["change_pct"]) < 0],
            key=lambda x: float(x["change_pct"])
        )[:5]
        return {"gainers": gainers, "losers": losers}
    except Exception as e:
        return {"error": str(e)}
    finally:
        db.close()