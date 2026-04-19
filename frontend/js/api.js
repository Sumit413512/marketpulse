const API_BASE = "http://localhost:8000";

async function fetchStocks() {
    const res = await fetch(`${API_BASE}/api/stocks`);
    return res.json();
}

async function fetchStockHistory(symbol, range = "1M") {
    const res = await fetch(`${API_BASE}/api/stock/${symbol}?range=${range}`);
    return res.json();
}

async function fetchSectors() {
    const res = await fetch(`${API_BASE}/api/sectors`);
    return res.json();
}

async function fetchScreener(params = {}) {
    const query = new URLSearchParams(params).toString();
    const res = await fetch(`${API_BASE}/api/screener?${query}`);
    return res.json();
}

async function fetchAnomalies() {
    const res = await fetch(`${API_BASE}/api/anomalies`);
    return res.json();
}

async function fetchTopMovers() {
    const res = await fetch(`${API_BASE}/api/top-movers`);
    return res.json();
}