let currentMode = 'presentation';
let performanceChartInstance = null;

document.addEventListener("DOMContentLoaded", () => {
    // Initial load tracking your own domain scale
    loadSearchConsoleData(currentMode, "");
    loadPageSpeedData();
    loadMemoryTimeline();
    // Wire up manual "Run Audit" button
    document.getElementById('runAuditBtn').addEventListener('click', () => {
        const urlInput = document.getElementById('targetUrl').value.trim();

        if (!urlInput) {
            alert("Please enter a URL first!");
            return;
        }

        // Fire both updates simultaneously!
        loadPageSpeedData(urlInput);
        loadSearchConsoleData(currentMode, urlInput);
    });

    // Mock vs Live Toggle Button
    document.getElementById('toggleDataBtn').addEventListener('click', (e) => {
        const urlInput = document.getElementById('targetUrl').value.trim();
        if (currentMode === 'presentation') {
            currentMode = 'live';
            e.target.innerText = "Switch to Mock Data";
            e.target.className = "px-4 py-1.5 text-xs font-semibold rounded-full bg-emerald-600/20 text-emerald-400 border border-emerald-500/30 hover:bg-emerald-600/40 transition";
        } else {
            currentMode = 'presentation';
            e.target.innerText = "Switch to Real GSC Data";
            e.target.className = "px-4 py-1.5 text-xs font-semibold rounded-full bg-slate-800 text-slate-300 border border-slate-700 hover:bg-slate-700 transition";
        }
        loadSearchConsoleData(currentMode, urlInput);
    });
});

async function loadSearchConsoleData(mode, targetUrl = "") {
    // Send both mode and the target url up to the local server
    const apiUrl = `/api/gsc?mode=${mode}&url=${encodeURIComponent(targetUrl)}`;

    document.getElementById("engineMode").innerText = "Fetching...";

    try {
        const response = await fetch(apiUrl);
        if (!response.ok) throw new Error("GSC Backend fault.");
        const data = await response.json();

        // Update Configuration Pill Badge
        const modeEl = document.getElementById("engineMode");
        modeEl.innerText = data.engine_mode;

        if (data.engine_mode === "LIVE_CONNECTION_ERROR") {
             modeEl.className = "px-3 py-1 text-xs font-semibold rounded-full bg-red-500/20 text-red-400 border border-red-500/30";
        } else if (data.engine_mode === "COMPETITOR_INTEL") {
             modeEl.className = "px-3 py-1 text-xs font-semibold rounded-full bg-indigo-500/20 text-indigo-400 border border-indigo-500/30";
        } else {
             modeEl.className = "px-3 py-1 text-xs font-semibold rounded-full bg-amber-500/20 text-amber-400 border border-amber-500/30";
        }

        // Map Numerical Stat Summaries
        document.getElementById("statClicks").innerText = data.summary.total_clicks.toLocaleString();
        document.getElementById("statImpressions").innerText = data.summary.total_impressions.toLocaleString();
        document.getElementById("statCtr").innerText = data.summary.avg_ctr + "%";
        document.getElementById("statPosition").innerText = data.summary.avg_position;

        // Render Keywords Data Table Rows
        const tbody = document.getElementById("keywordTableBody");
        tbody.innerHTML = "";

        data.top_keywords.forEach(item => {
            const row = document.createElement("tr");
            row.className = "border-b border-slate-900 hover:bg-slate-900/40 transition";
            row.innerHTML = `
                <td class="py-3 px-4 font-medium text-slate-200">${item.keyword}</td>
                <td class="py-3 px-4 text-right">${item.clicks.toLocaleString()}</td>
                <td class="py-3 px-4 text-right">${item.impressions.toLocaleString()}</td>
                <td class="py-3 px-4 text-right text-sky-400 font-semibold">${item.position}</td>
            `;
            tbody.appendChild(row);
        });

        // Destroy old canvas chart frame before making a new one to prevent glitchy overlays
        if (performanceChartInstance) {
            performanceChartInstance.destroy();
        }

        if (data.historical_data && data.historical_data.length > 0) {
            const dates = data.historical_data.map(d => d.date);
            const clicksTimeline = data.historical_data.map(d => d.clicks);
            const impressionsTimeline = data.historical_data.map(d => d.impressions);

            const ctx = document.getElementById('performanceChart').getContext('2d');
            performanceChartInstance = new Chart(ctx, {
                type: 'line',
                data: {
                    labels: dates,
                    datasets: [
                        {
                            label: 'Daily Clicks',
                            data: clicksTimeline,
                            borderColor: '#0D9E75',
                            backgroundColor: 'rgba(13, 158, 117, 0.08)',
                            borderWidth: 2,
                            tension: 0.3,
                            yAxisID: 'yClicks'
                        },
                        {
                            label: 'Daily Impressions',
                            data: impressionsTimeline,
                            borderColor: '#7C3AED',
                            backgroundColor: 'transparent',
                            borderWidth: 1.5,
                            borderDash: [4, 4],
                            tension: 0.3,
                            yAxisID: 'yImpressions'
                        }
                    ]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: { legend: { labels: { color: '#94A3B8' } } },
                    scales: {
                        x: { grid: { display: false }, ticks: { color: '#94A3B8' } },
                        yClicks: { type: 'linear', position: 'left', grid: { color: '#E2E8F0' }, ticks: { color: '#0D9E75' } },
                        yImpressions: { type: 'linear', position: 'right', grid: { display: false }, ticks: { color: '#7C3AED' } }
                    }
                }
            });
        }

    } catch (error) {
        console.error("GSC Component Error:", error);
        document.getElementById("engineMode").innerText = "Engine Connection Error";
    }
}

async function loadPageSpeedData(targetUrl) {
    const myDomain = targetUrl || "https://verisimilitude.uk";

    const scoreEl = document.getElementById("speedScore");
    scoreEl.innerText = "Loading...";
    scoreEl.className = "text-2xl font-black text-amber-400";
    document.getElementById("speedFcp").innerText = "-";
    document.getElementById("speedLcp").innerText = "-";

    try {
        const speedResponse = await fetch(`/api/pagespeed?url=${encodeURIComponent(myDomain)}`);
        if (!speedResponse.ok) throw new Error(`HTTP Error Status: ${speedResponse.status}`);
        const speedData = await speedResponse.json();

        if (speedData.error || speedData.status === "ERROR") {
            scoreEl.innerText = "API Error";
            return;
        }

        scoreEl.innerText = speedData.score + "/100";
        document.getElementById("speedFcp").innerText = speedData.fcp || "-";
        document.getElementById("speedLcp").innerText = speedData.lcp || "-";

        if (speedData.score >= 90) scoreEl.className = "text-2xl font-black text-emerald-400";
        else if (speedData.score >= 50) scoreEl.className = "text-2xl font-black text-amber-400";
        else scoreEl.className = "text-2xl font-black text-red-500";

    } catch (err) {
        console.error("❌ PageSpeed error:", err);
        scoreEl.innerText = "Offline";
    }
}

async function loadMemoryTimeline() {
    const timelineContainer = document.getElementById('memoryTimeline');
    try {
        const response = await fetch('/api/memory');
        const memoryData = await response.json();

        if (!memoryData || memoryData.length === 0) {
            timelineContainer.innerHTML = `<p class="text-sm text-slate-500">No autonomous actions logged yet. Run Agent Gamma in the AI Center to populate this timeline.</p>`;
            return;
        }

        timelineContainer.innerHTML = ''; // Clear loading text

        // Reverse to show newest PRs at the top
        memoryData.reverse().forEach(entry => {
            const item = document.createElement('div');
            item.className = "relative";

            // The visual timeline dot
            const dot = `<div class="absolute -left-[27px] top-1.5 h-3 w-3 rounded-full bg-indigo-500 ring-4 ring-slate-950"></div>`;

            item.innerHTML = `
                ${dot}
                <span class="text-xs font-bold text-indigo-400">${entry.date}</span>
                <h4 class="text-sm font-semibold text-slate-200 mt-1">Updated File: <span class="font-mono text-emerald-400">${entry.file_changed}</span></h4>
                <p class="text-xs text-slate-400 mt-1">${entry.action_reason}</p>
                <div class="mt-3 flex items-center space-x-3">
                    <a href="${entry.pr_url}" target="_blank" class="text-xs bg-slate-800 hover:bg-slate-700 text-slate-300 border border-slate-700 px-3 py-1 rounded transition font-medium">View PR Code</a>
                    <span class="text-[11px] text-slate-500 border border-slate-800 px-2 py-1 rounded-full bg-slate-900">Traffic Baseline: ${entry.baseline_clicks} Clicks</span>
                </div>
            `;
            timelineContainer.appendChild(item);
        });

    } catch (err) {
        console.error("Memory Timeline Error:", err);
        timelineContainer.innerHTML = `<p class="text-sm text-red-400">Failed to load memory databank.</p>`;
    }
}