function formatPrice(price) {
    return "₹" + Number(price).toLocaleString("en-IN", {
        minimumFractionDigits: 2,
        maximumFractionDigits: 2
    });
}

function formatChange(pct) {
    const sign = pct >= 0 ? "+" : "";
    return sign + Number(pct).toFixed(2) + "%";
}

function colorClass(pct) {
    return pct >= 0 ? "up" : "down";
}

function severityBadge(severity) {
    const map = {
        "HIGH":   "badge-high",
        "MEDIUM": "badge-medium",
        "LOW":    "badge-low"
    };
    return `<span class="badge ${map[severity] || 'badge-low'}">${severity}</span>`;
}

function isMarketOpen() {
    const now  = new Date();
    const ist  = new Date(now.toLocaleString("en-US", { timeZone: "Asia/Kolkata" }));
    const hour = ist.getHours();
    const min  = ist.getMinutes();
    const day  = ist.getDay();
    if (day === 0 || day === 6) return false;
    const open  = hour > 9  || (hour === 9  && min >= 15);
    const close = hour < 15 || (hour === 15 && min <= 30);
    return open && close;
}

function setMarketStatus() {
    const dot  = document.querySelector(".status-dot");
    const text = document.getElementById("status-text");
    if (!dot || !text) return;
    if (isMarketOpen()) {
        dot.style.background = "#3fb950";
        text.textContent = "Market Open";
    } else {
        dot.style.background = "#f85149";
        text.textContent = "Market Closed";
    }
}