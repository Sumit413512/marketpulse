-- dimension table: stocks
CREATE TABLE IF NOT EXISTS dim_stock (
    stock_id    SERIAL PRIMARY KEY,
    symbol      VARCHAR(20)  UNIQUE NOT NULL,
    company     VARCHAR(100),
    sector      VARCHAR(50),
    exchange    VARCHAR(20)  DEFAULT 'NSE',
    created_at  TIMESTAMP    DEFAULT NOW()
);

-- dimension table: date
CREATE TABLE IF NOT EXISTS dim_date (
    date_id     SERIAL PRIMARY KEY,
    full_date   DATE UNIQUE NOT NULL,
    day         INT,
    month       INT,
    year        INT,
    quarter     INT,
    day_name    VARCHAR(10),
    is_weekend  BOOLEAN
);

-- fact table: every price tick
CREATE TABLE IF NOT EXISTS fact_ticks (
    tick_id     SERIAL PRIMARY KEY,
    stock_id    INT REFERENCES dim_stock(stock_id),
    date_id     INT REFERENCES dim_date(date_id),
    price       NUMERIC(10,2),
    open        NUMERIC(10,2),
    day_high    NUMERIC(10,2),
    day_low     NUMERIC(10,2),
    volume      BIGINT,
    change_pct  NUMERIC(6,2),
    day_range   NUMERIC(10,2),
    is_gaining  BOOLEAN,
    timestamp   TIMESTAMP NOT NULL
);

-- mart table: daily OHLCV summary per stock
CREATE TABLE IF NOT EXISTS mart_daily_ohlcv (
    id          SERIAL PRIMARY KEY,
    symbol      VARCHAR(20),
    trade_date  DATE,
    open        NUMERIC(10,2),
    high        NUMERIC(10,2),
    low         NUMERIC(10,2),
    close       NUMERIC(10,2),
    volume      BIGINT,
    change_pct  NUMERIC(6,2),
    UNIQUE(symbol, trade_date)
);

-- mart table: sector summary
CREATE TABLE IF NOT EXISTS mart_sector_summary (
    id            SERIAL PRIMARY KEY,
    sector        VARCHAR(50),
    trade_date    DATE,
    avg_change    NUMERIC(6,2),
    total_volume  BIGINT,
    gainers       INT,
    losers        INT,
    UNIQUE(sector, trade_date)
);