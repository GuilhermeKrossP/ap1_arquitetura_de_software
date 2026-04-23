const moneyFormat = new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL' });

async function initDashboard() {
    const loader = document.getElementById('global-stats');
    loader.textContent = "Buscando Ofertas...";

    try {
        const response = await fetch('/api/variants');
        const products = await response.json();

        loader.innerHTML = `Monitorando <span style="color:var(--accent-secondary)">${products.length}</span> Produtos Únicos`;

        const grid = document.getElementById('dashboard-grid');
        grid.innerHTML = '';

        for (const p of products) {
            fetchStats(p.asin, grid);
        }

    } catch (err) {
        loader.textContent = "Erro grave de conexão.";
        console.error(err);
    }
}

async function fetchStats(asin, gridContainer) {
    try {
        const res = await fetch(`/api/history?asin=${asin}`);
        const stats = await res.json();

        if (stats.error || !stats.timeline || stats.timeline.length === 0) return;

        renderCard(stats, gridContainer);

    } catch (err) {
        console.error("Falha ao buscar ASIN", asin, err);
    }
}

function renderCard(stats, container) {
    const latest = stats.timeline[stats.timeline.length - 1];

    // 🔥 VALIDAÇÃO FORTE (evita lixo)
    if (!latest || !latest.url || !latest.image_url || !latest.title) {
        console.warn("Produto inválido descartado:", stats);
        return;
    }

    const card = document.createElement('div');
    card.className = 'card';

    let trendClass = 'trend-neutral';
    let trendIcon = '➖';
    let trendText = 'Estável';

    const prices = stats.timeline.map(t => parseFloat(t.price));
    if (prices.length >= 2) {
        const diff = prices[prices.length - 1] - prices[prices.length - 2];
        if (diff < 0) {
            trendClass = 'trend-down';
            trendIcon = '⏬';
            trendText = "Queda " + moneyFormat.format(Math.abs(diff));
        } else if (diff > 0) {
            trendClass = 'trend-up';
            trendIcon = '⏫';
            trendText = "Sobe " + moneyFormat.format(diff);
        }
    }

    card.innerHTML = `
        <div class="card-header">
            <div class="header-wrapper">
                <img src="${latest.image_url}" class="product-image" loading="lazy" alt="${latest.title}">
                <h3 class="variant-title">${latest.title.toUpperCase()}</h3>
            </div>

            <div class="price-row">
                <span class="current-price">${moneyFormat.format(stats.current_price)}</span>
                <span class="trend-badge ${trendClass}">${trendIcon} ${trendText}</span>
            </div>
        </div>

        <div class="metrics-grid">
            <div class="metric-item">
                <div class="metric-label">Mínimo Histórico</div>
                <div class="metric-value" style="color: #22c55e">
                    ${moneyFormat.format(stats.lowest_historical_price)}
                </div>
            </div>
            <div class="metric-item">
                <div class="metric-label">Pico (Max)</div>
                <div class="metric-value" style="color: #ef4444">
                    ${moneyFormat.format(stats.highest_historical_price)}
                </div>
            </div>
        </div>

        <div class="chart-container" style="height: 120px; margin: 15px 0;">
            <canvas id="chart-${stats.asin}"></canvas>
        </div>
        
        <a href="${latest.url}" target="_blank" class="buy-button">
            Ir à Loja
        </a>
    `;

    container.appendChild(card);
    renderChart(stats, `chart-${stats.asin}`);
}

function renderChart(stats, canvasId) {
    const canvas = document.getElementById(canvasId);
    if (!canvas) return;

    const ctx = canvas.getContext('2d');

    const labels = stats.timeline.map(t => {
        const date = new Date(t.timestamp);
        return `${date.getDate()}/${date.getMonth() + 1}`;
    });

    const data = stats.timeline.map(t => parseFloat(t.price));

    let gradient = ctx.createLinearGradient(0, 0, 0, 100);
    gradient.addColorStop(0, 'rgba(87, 45, 145, 0.2)');
    gradient.addColorStop(1, 'rgba(87, 45, 145, 0)');

    new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{
                data: data,
                borderColor: '#572d91',
                backgroundColor: gradient,
                borderWidth: 2,
                pointRadius: 0,
                fill: true,
                tension: 0.4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { display: false } },
            scales: {
                x: { display: false },
                y: { display: false }
            }
        }
    });
}

document.addEventListener('DOMContentLoaded', () => {
    initDashboard();

    const searchInput = document.getElementById('searchInput');
    if (searchInput) {
        searchInput.addEventListener('input', (e) => {
            const searchTerm = e.target.value.toLowerCase();
            const cards = document.querySelectorAll('.card');

            cards.forEach(card => {
                const titleText = card.querySelector('.variant-title').textContent.toLowerCase();
                card.style.display = titleText.includes(searchTerm) ? '' : 'none';
            });
        });
    }
});