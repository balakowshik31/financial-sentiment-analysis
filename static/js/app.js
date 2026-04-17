/**
 * FinSent AI — Frontend Logic
 * Handles sentiment analysis requests, metrics display, and UI interactions.
 */

// ============================================
// Sample texts
// ============================================
const SAMPLES = {
    positive: "NVIDIA reports record quarterly revenue of $22.1 billion, beating Wall Street expectations by 18%, driven by unprecedented demand for AI computing chips.",
    negative: "Major bank stocks plummet as Federal Reserve signals aggressive rate hikes, with Goldman Sachs and JPMorgan shares falling over 12% in early trading.",
    neutral: "Apple Inc. announces the date for its annual shareholder meeting, where the board of directors will present the company's strategic review and operational metrics.",
};

// ============================================
// Sentiment Analysis
// ============================================
async function analyzeText() {
    const input = document.getElementById("news-input");
    const text = input.value.trim();

    if (!text) {
        shakeElement(input);
        return;
    }

    showLoading();

    try {
        const response = await fetch("/analyze", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ text }),
        });

        const data = await response.json();

        if (data.error) {
            showError(data.error);
            return;
        }

        showResult(data);
    } catch (error) {
        showError("Failed to connect to the server. Make sure Flask is running.");
        console.error("Analysis error:", error);
    }
}

function showLoading() {
    document.getElementById("result-empty").classList.add("hidden");
    document.getElementById("result-content").classList.add("hidden");
    document.getElementById("result-loading").classList.remove("hidden");
}

function showResult(data) {
    document.getElementById("result-loading").classList.add("hidden");
    document.getElementById("result-empty").classList.add("hidden");
    document.getElementById("result-content").classList.remove("hidden");

    // Sentiment badge
    const badge = document.getElementById("sentiment-badge");
    badge.className = `sentiment-result ${data.sentiment}`;

    const icons = { positive: "📈", negative: "📉", neutral: "📊" };
    document.getElementById("sentiment-icon").textContent = icons[data.sentiment] || "📊";
    document.getElementById("sentiment-label").textContent = data.sentiment;

    // Confidence bars
    const barsContainer = document.getElementById("confidence-bars");
    barsContainer.innerHTML = "";

    const order = ["positive", "negative", "neutral"];
    order.forEach((key) => {
        const value = data.confidence[key] || 0;
        const item = document.createElement("div");
        item.className = "confidence-bar-item";
        item.innerHTML = `
            <div class="confidence-bar-header">
                <span class="confidence-bar-label">${key}</span>
                <span class="confidence-bar-value">${value.toFixed(1)}%</span>
            </div>
            <div class="confidence-bar-track">
                <div class="confidence-bar-fill ${key}" style="width: 0%"></div>
            </div>
        `;
        barsContainer.appendChild(item);

        // Animate bar fill
        requestAnimationFrame(() => {
            requestAnimationFrame(() => {
                item.querySelector(".confidence-bar-fill").style.width = `${value}%`;
            });
        });
    });

    // Processed text
    document.getElementById("processed-text").textContent = data.processed_text;
}

function showError(message) {
    document.getElementById("result-loading").classList.add("hidden");
    document.getElementById("result-content").classList.add("hidden");

    const emptyEl = document.getElementById("result-empty");
    emptyEl.classList.remove("hidden");
    emptyEl.innerHTML = `
        <div class="empty-icon" style="color: var(--negative);">
            <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
                <circle cx="12" cy="12" r="10"></circle>
                <line x1="15" y1="9" x2="9" y2="15"></line>
                <line x1="9" y1="9" x2="15" y2="15"></line>
            </svg>
        </div>
        <p style="color: var(--negative);">${message}</p>
    `;
}

// ============================================
// Batch Analysis
// ============================================
async function batchAnalyze() {
    const input = document.getElementById("batch-input");
    const text = input.value.trim();

    if (!text) {
        shakeElement(input);
        return;
    }

    const texts = text.split("\n").filter((line) => line.trim().length > 0);

    if (texts.length === 0) return;

    const btn = document.getElementById("batch-btn");
    btn.disabled = true;
    btn.innerHTML = `<div class="loader" style="width:20px;height:20px;">
        <div class="loader-ring" style="border-width:2px;"></div>
    </div> Analyzing...`;

    try {
        const response = await fetch("/batch_analyze", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ texts }),
        });

        const data = await response.json();

        if (data.error) {
            alert(data.error);
            return;
        }

        const resultsContainer = document.getElementById("batch-results");
        resultsContainer.classList.remove("hidden");
        resultsContainer.innerHTML = "";

        // Summary
        const counts = { positive: 0, negative: 0, neutral: 0 };
        data.results.forEach((r) => counts[r.sentiment]++);

        const summary = document.createElement("div");
        summary.style.cssText = "display:flex;gap:1rem;margin-bottom:1rem;padding:1rem;background:rgba(108,140,255,0.04);border-radius:12px;border:1px solid rgba(99,115,175,0.12);";
        summary.innerHTML = `
            <div style="flex:1;text-align:center;">
                <div style="font-size:1.3rem;font-weight:800;color:var(--positive);">${counts.positive}</div>
                <div style="font-size:0.72rem;color:var(--text-muted);text-transform:uppercase;letter-spacing:0.05em;">Positive</div>
            </div>
            <div style="flex:1;text-align:center;">
                <div style="font-size:1.3rem;font-weight:800;color:var(--negative);">${counts.negative}</div>
                <div style="font-size:0.72rem;color:var(--text-muted);text-transform:uppercase;letter-spacing:0.05em;">Negative</div>
            </div>
            <div style="flex:1;text-align:center;">
                <div style="font-size:1.3rem;font-weight:800;color:var(--neutral);">${counts.neutral}</div>
                <div style="font-size:0.72rem;color:var(--text-muted);text-transform:uppercase;letter-spacing:0.05em;">Neutral</div>
            </div>
        `;
        resultsContainer.appendChild(summary);

        data.results.forEach((result, i) => {
            const item = document.createElement("div");
            item.className = "batch-item";
            item.style.animationDelay = `${i * 0.05}s`;
            item.innerHTML = `
                <div class="batch-sentiment-dot ${result.sentiment}"></div>
                <div class="batch-text">${result.text}</div>
                <span class="batch-label ${result.sentiment}">${result.sentiment}</span>
            `;
            resultsContainer.appendChild(item);
        });
    } catch (error) {
        alert("Failed to connect to the server.");
        console.error(error);
    } finally {
        btn.disabled = false;
        btn.innerHTML = `<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <rect x="3" y="3" width="7" height="7"></rect>
            <rect x="14" y="3" width="7" height="7"></rect>
            <rect x="14" y="14" width="7" height="7"></rect>
            <rect x="3" y="14" width="7" height="7"></rect>
        </svg> Analyze All`;
    }
}

// ============================================
// Metrics Loading
// ============================================
async function loadMetrics() {
    try {
        const response = await fetch("/metrics");
        const data = await response.json();

        if (data.error) {
            console.log("Metrics not available yet.");
            return;
        }

        renderMetrics(data);
    } catch (error) {
        console.log("Could not load metrics:", error);
    }
}

function renderMetrics(data) {
    const grid = document.getElementById("metrics-grid");
    const matrixGrid = document.getElementById("matrix-grid");

    const models = [
        { key: "logistic_regression", name: "Logistic Regression", data: data.logistic_regression },
        { key: "naive_bayes", name: "Naive Bayes", data: data.naive_bayes },
    ];

    const bestModel = data.model_info?.best_model || "";

    grid.innerHTML = "";
    matrixGrid.innerHTML = "";

    // Update hero accuracy stat
    if (data.model_info) {
        const accEl = document.getElementById("stat-accuracy");
        if (accEl) {
            accEl.textContent = `${(data.model_info.accuracy * 100).toFixed(0)}%`;
        }
    }

    models.forEach((model) => {
        if (!model.data) return;

        const isBest = model.key === bestModel;

        // Metric card
        const card = document.createElement("div");
        card.className = "metric-card";
        card.innerHTML = `
            <div class="metric-card-header">
                <span class="metric-card-name">${model.name}</span>
                <span class="metric-card-badge ${isBest ? "best" : ""}">${isBest ? "★ Best Model" : "Model"}</span>
            </div>
            <div class="metric-scores">
                <div class="metric-score">
                    <div class="metric-score-value">${(model.data.accuracy * 100).toFixed(1)}%</div>
                    <div class="metric-score-label">Accuracy</div>
                </div>
                <div class="metric-score">
                    <div class="metric-score-value">${(model.data.precision * 100).toFixed(1)}%</div>
                    <div class="metric-score-label">Precision</div>
                </div>
                <div class="metric-score">
                    <div class="metric-score-value">${(model.data.recall * 100).toFixed(1)}%</div>
                    <div class="metric-score-label">Recall</div>
                </div>
                <div class="metric-score">
                    <div class="metric-score-value">${(model.data.f1_score * 100).toFixed(1)}%</div>
                    <div class="metric-score-label">F1 Score</div>
                </div>
            </div>
        `;
        grid.appendChild(card);

        // Confusion matrix
        if (model.data.confusion_matrix) {
            const cm = model.data.confusion_matrix;
            const labels = ["negative", "neutral", "positive"];

            const matrixCard = document.createElement("div");
            matrixCard.className = "matrix-card";

            let tableHTML = `<div class="matrix-title">${model.name} — Confusion Matrix</div>`;
            tableHTML += '<table class="matrix-table"><thead><tr><th></th>';
            labels.forEach((l) => (tableHTML += `<th>${l.slice(0, 3).toUpperCase()}</th>`));
            tableHTML += "</tr></thead><tbody>";

            cm.forEach((row, i) => {
                tableHTML += `<tr><th>${labels[i].slice(0, 3).toUpperCase()}</th>`;
                row.forEach((val, j) => {
                    const isDiag = i === j;
                    tableHTML += `<td class="${isDiag ? "diagonal" : ""}">${val}</td>`;
                });
                tableHTML += "</tr>";
            });

            tableHTML += "</tbody></table>";
            matrixCard.innerHTML = tableHTML;
            matrixGrid.appendChild(matrixCard);
        }
    });
}

// ============================================
// UI Helpers
// ============================================
function useSample(type) {
    const input = document.getElementById("news-input");
    input.value = SAMPLES[type] || "";
    input.focus();

    // Visual feedback
    input.style.borderColor = "var(--border-active)";
    setTimeout(() => (input.style.borderColor = ""), 500);
}

function clearInput() {
    document.getElementById("news-input").value = "";
    document.getElementById("result-empty").classList.remove("hidden");
    document.getElementById("result-content").classList.add("hidden");
    document.getElementById("result-loading").classList.add("hidden");

    // Reset empty state content
    document.getElementById("result-empty").innerHTML = `
        <div class="empty-icon">
            <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
                <polyline points="22 12 18 12 15 21 9 3 6 12 2 12"></polyline>
            </svg>
        </div>
        <p>Enter financial news text and click <strong>Analyze</strong> to see results</p>
    `;
}

function shakeElement(el) {
    el.style.animation = "none";
    el.offsetHeight; // Trigger reflow
    el.style.animation = "shake 0.5s ease-in-out";
    el.style.borderColor = "var(--negative-border)";
    setTimeout(() => {
        el.style.borderColor = "";
        el.style.animation = "";
    }, 600);
}

// Shake animation
const styleSheet = document.createElement("style");
styleSheet.textContent = `
    @keyframes shake {
        0%, 100% { transform: translateX(0); }
        20% { transform: translateX(-6px); }
        40% { transform: translateX(6px); }
        60% { transform: translateX(-4px); }
        80% { transform: translateX(4px); }
    }
`;
document.head.appendChild(styleSheet);

// ============================================
// Navigation
// ============================================
document.querySelectorAll(".nav-link").forEach((link) => {
    link.addEventListener("click", function (e) {
        document.querySelectorAll(".nav-link").forEach((l) => l.classList.remove("active"));
        this.classList.add("active");
    });
});

// Keyboard shortcut: Ctrl/Cmd + Enter to analyze
document.getElementById("news-input").addEventListener("keydown", function (e) {
    if ((e.ctrlKey || e.metaKey) && e.key === "Enter") {
        e.preventDefault();
        analyzeText();
    }
});

// ============================================
// Initialize
// ============================================
document.addEventListener("DOMContentLoaded", () => {
    loadMetrics();
});
