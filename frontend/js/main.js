async function loadStocks() {
    try {
        const stocks = await fetchStocks();
        if (!stocks || stocks.error) return;

        // update metrics
        const gainers = stocks.filter(s => s.change_pct > 0);
        const losers  = stocks.filter(s => s.change_pct < 0);

        document.getElementById("total-stocks").textContent  = stocks.length;
        document.getElementById("total-gainers").textContent = gainers.length;
        document.getElementById("total-losers").textContent  = losers.length;
        document.getElementById("last-updated").textContent  =
            new Date().toLocaleTimeString("en-IN");

        // render ticker strip
        const tickerInner = document.getElementById("ticker-inner");
        tickerInner.innerHTML = stocks.map(s => `
            <span class="ticker-item">
                <span class="t-symbol">${s.symbol}</span>
                <span class="t-price">${formatPrice(s.price)}</span>
                <span class="${colorClass(s.change_pct)}">${formatChange(s.change_pct)}</span>
            </span>
        `).join("");

        // render stock cards
        const grid = document.getElementById("stocks-grid");
        grid.innerHTML = stocks.map(s => `
            <div class="stock-card ${s.change_pct >= 0 ? 'gaining' : 'losing'}"
                 onclick="window.location='stock.html?symbol=${s.symbol}'">
                <div class="sc-symbol">${s.symbol}</div>
                <div class="sc-sector">${s.sector}</div>
                <div class="sc-price">${formatPrice(s.price)}</div>
                <div class="sc-change ${colorClass(s.change_pct)}">
                    ${formatChange(s.change_pct)}
                </div>
            </div>
        `).join("");

    } catch(e) {
        console.error("Error loading stocks:", e);
    }
}

async function loadMovers() {
    try {
        const data = await fetchTopMovers();
        if (!data || data.error) return;

        const gainersList = document.getElementById("gainers-list");
        const losersList  = document.getElementById("losers-list");

        if (data.gainers && data.gainers.length > 0) {
            gainersList.innerHTML = data.gainers.map(s => `
                <div class="mover-row"
                     onclick="window.location='stock.html?symbol=${s.symbol}'">
                    <div>
                        <div class="mover-symbol">${s.symbol}</div>
                        <div class="mover-price">${formatPrice(s.price)}</div>
                    </div>
                    <div class="sc-change up">${formatChange(s.change_pct)}</div>
                </div>
            `).join("");
        } else {
            gainersList.innerHTML = '<div class="empty">No gainers today</div>';
        }

        if (data.losers && data.losers.length > 0) {
            losersList.innerHTML = data.losers.map(s => `
                <div class="mover-row"
                     onclick="window.location='stock.html?symbol=${s.symbol}'">
                    <div>
                        <div class="mover-symbol">${s.symbol}</div>
                        <div class="mover-price">${formatPrice(s.price)}</div>
                    </div>
                    <div class="sc-change down">${formatChange(s.change_pct)}</div>
                </div>
            `).join("");
        } else {
            losersList.innerHTML = '<div class="empty">No losers today</div>';
        }

    } catch(e) {
        console.error("Error loading movers:", e);
    }
}

// init
setMarketStatus();
loadStocks();
loadMovers();

// refresh every 10 seconds
setInterval(() => {
    loadStocks();
    loadMovers();
    setMarketStatus();
}, 10000);