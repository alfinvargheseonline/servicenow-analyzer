/* ==========================================================================
   ServiceNow SC Ticket Analyzer — Frontend Logic
   ========================================================================== */

(function () {
    "use strict";

    // -------------------------------------------------------------------
    // DOM refs
    // -------------------------------------------------------------------
    const $ticketList     = document.getElementById("ticket-list");
    const $searchInput    = document.getElementById("search-input");
    const $filterPriority = document.getElementById("filter-priority");
    const $filterState    = document.getElementById("filter-state");
    const $emptyState     = document.getElementById("empty-state");
    const $ticketDetail   = document.getElementById("ticket-detail");
    const $analysisCard   = document.getElementById("analysis-card");
    const $analysisLoading = document.getElementById("analysis-loading");
    const $btnAnalyze     = document.getElementById("btn-analyze");
    const $btnAnalyzeAll  = document.getElementById("btn-analyze-all");
    const $btnBenchmarks  = document.getElementById("btn-benchmarks");
    const $ollamaStatus   = document.getElementById("ollama-status");
    const $toastContainer = document.getElementById("toast-container");

    // Performance fields
    const $analysisPerf      = document.getElementById("analysis-performance");
    const $perfLatency       = document.getElementById("perf-latency");
    const $perfTps           = document.getElementById("perf-tps");
    const $perfPromptTokens  = document.getElementById("perf-prompt-tokens");
    const $perfGenTokens     = document.getElementById("perf-gen-tokens");

    // Modal fields
    const $benchmarkModal    = document.getElementById("benchmark-modal");
    const $btnCloseModal     = document.getElementById("btn-close-modal");
    const $btnRunBenchmark   = document.getElementById("btn-run-benchmark");
    const $benchmarkLog      = document.getElementById("benchmark-log");
    const $statAvgLatency    = document.getElementById("stat-avg-latency");
    const $statAvgTps        = document.getElementById("stat-avg-tps");
    const $statTotalCount    = document.getElementById("stat-total-count");

    // Detail fields
    const $detailId        = document.getElementById("detail-ticket-id");
    const $detailPriority  = document.getElementById("detail-priority");
    const $detailState     = document.getElementById("detail-state");
    const $detailShortDesc = document.getElementById("detail-short-desc");
    const $detailDesc      = document.getElementById("detail-description");
    const $detailOpenedBy  = document.getElementById("detail-opened-by");
    const $detailCategory  = document.getElementById("detail-category");
    const $detailOpenedAt  = document.getElementById("detail-opened-at");

    // Analysis fields
    const $analysisSummary       = document.getElementById("analysis-summary");
    const $analysisTeam          = document.getElementById("analysis-team");
    const $analysisCategory      = document.getElementById("analysis-category");
    const $analysisMethod        = document.getElementById("analysis-method");
    const $analysisJustification = document.getElementById("analysis-justification");
    const $analysisActions       = document.getElementById("analysis-actions");
    const $analysisResolution    = document.getElementById("analysis-resolution");

    // -------------------------------------------------------------------
    // State
    // -------------------------------------------------------------------
    let tickets = [];
    let activeTicketId = null;
    let performanceStats = {
        latencies: [],
        tps: [],
        count: 0
    };

    // -------------------------------------------------------------------
    // API helpers
    // -------------------------------------------------------------------
    async function api(path, method = "GET") {
        try {
            const res = await fetch(path, { method });
            if (!res.ok) throw new Error(`HTTP ${res.status}`);
            return await res.json();
        } catch (err) {
            console.error("API error:", err);
            toast(`API error: ${err.message}`, "error");
            throw err;
        }
    }

    // -------------------------------------------------------------------
    // Toasts
    // -------------------------------------------------------------------
    function toast(message, type = "info") {
        const el = document.createElement("div");
        el.className = `toast ${type}`;
        el.textContent = message;
        $toastContainer.appendChild(el);
        setTimeout(() => el.remove(), 3200);
    }

    // -------------------------------------------------------------------
    // Priority helpers
    // -------------------------------------------------------------------
    function priorityClass(priority) {
        if (priority.includes("Critical")) return "priority-critical";
        if (priority.includes("High"))     return "priority-high";
        if (priority.includes("Moderate")) return "priority-moderate";
        if (priority.includes("Low"))      return "priority-low";
        return "";
    }

    function priorityLabel(priority) {
        if (priority.includes("Critical")) return "Critical";
        if (priority.includes("High"))     return "High";
        if (priority.includes("Moderate")) return "Moderate";
        if (priority.includes("Low"))      return "Low";
        return priority;
    }

    // -------------------------------------------------------------------
    // Render ticket list
    // -------------------------------------------------------------------
    function renderTicketList() {
        const search = $searchInput.value.toLowerCase();
        const priFilter = $filterPriority.value;
        const stateFilter = $filterState.value;

        const filtered = tickets.filter(t => {
            if (priFilter && t.priority !== priFilter) return false;
            if (stateFilter && t.state !== stateFilter) return false;
            if (search) {
                const hay = `${t.ticket_id} ${t.short_description} ${t.description} ${t.category}`.toLowerCase();
                if (!hay.includes(search)) return false;
            }
            return true;
        });

        $ticketList.innerHTML = filtered.map(t => {
            const isActive   = t.ticket_id === activeTicketId;
            const analysed   = t.analysis ? "analysed" : "";
            const teamLabel  = t.analysis ? t.analysis.team : "";
            return `
                <li class="ticket-list-item ${isActive ? "active" : ""} ${analysed}"
                    data-id="${t.ticket_id}">
                    <div class="ticket-item-header">
                        <span class="ticket-item-id">${t.ticket_id}</span>
                        <span class="ticket-item-priority ${priorityClass(t.priority)}">
                            ${priorityLabel(t.priority)}
                        </span>
                    </div>
                    <div class="ticket-item-title">${t.short_description}</div>
                    <div class="ticket-item-meta">
                        <span>${t.state}</span>
                        <span>${t.opened_by}</span>
                    </div>
                    ${teamLabel ? `<div class="ticket-item-team">→ ${teamLabel}</div>` : ""}
                </li>`;
        }).join("");

        // Attach click handlers
        $ticketList.querySelectorAll(".ticket-list-item").forEach(el => {
            el.addEventListener("click", () => selectTicket(el.dataset.id));
        });
    }

    // -------------------------------------------------------------------
    // Select a ticket & show detail
    // -------------------------------------------------------------------
    function selectTicket(ticketId) {
        activeTicketId = ticketId;
        const t = tickets.find(x => x.ticket_id === ticketId);
        if (!t) return;

        // Populate detail view
        $detailId.textContent        = t.ticket_id;
        $detailShortDesc.textContent = t.short_description;
        $detailDesc.textContent      = t.description;
        $detailOpenedBy.textContent  = t.opened_by;
        $detailCategory.textContent  = t.category;
        $detailOpenedAt.textContent  = t.opened_at;

        // Priority badge
        $detailPriority.textContent = priorityLabel(t.priority);
        $detailPriority.className = `priority-badge ${priorityClass(t.priority)}`;

        // State badge
        $detailState.textContent = t.state;

        // Show / hide
        $emptyState.classList.add("hidden");
        $ticketDetail.classList.remove("hidden");
        $analysisLoading.classList.add("hidden");

        // Show analysis if exists
        if (t.analysis) {
            showAnalysis(t.analysis);
        } else {
            $analysisCard.classList.add("hidden");
        }

        renderTicketList();
    }

    // -------------------------------------------------------------------
    // Show analysis results
    // -------------------------------------------------------------------
    function showAnalysis(analysis) {
        $analysisSummary.textContent       = analysis.summary || "—";
        $analysisTeam.textContent          = analysis.team || "—";
        $analysisCategory.textContent      = analysis.category || "—";
        $analysisMethod.textContent        = analysis.method || "—";
        $analysisJustification.textContent = analysis.priority_justification || "—";

        // Performance
        if (analysis._performance) {
            const p = analysis._performance;
            const latencySec = (p.total_duration / 1e9).toFixed(1);
            const tps = (p.eval_count / (p.eval_duration / 1e9)).toFixed(2);
            
            $perfLatency.textContent = `${latencySec}s`;
            $perfTps.textContent = `${tps}`;
            $perfPromptTokens.textContent = p.prompt_eval_count;
            $perfGenTokens.textContent = p.eval_count;
            $analysisPerf.classList.remove("hidden");

            // Update stats
            recordMetric(parseFloat(latencySec), parseFloat(tps), false);
        } else {
            $analysisPerf.classList.add("hidden");
        }

        // Actions
        const actions = analysis.suggested_actions || [];
        $analysisActions.innerHTML = actions
            .map(a => `<li>${a}</li>`)
            .join("");

        // Resolution suggestion
        $analysisResolution.textContent = analysis.resolution_suggestion || "No resolution suggestion available.";

        $analysisCard.classList.remove("hidden");
        $analysisCard.style.animation = "none";
        // Force reflow to restart animation
        void $analysisCard.offsetHeight;
        $analysisCard.style.animation = "slideUp 0.35s ease";
    }

    function recordMetric(latency, tps, silent = true) {
        performanceStats.latencies.push(latency);
        performanceStats.tps.push(tps);
        performanceStats.count++;
        updateStatsUI();
        
        if (!silent) {
            addToLog(`Manual Analysis`, latency, tps);
        }
    }

    function updateStatsUI() {
        const avg = arr => arr.length ? (arr.reduce((a, b) => a + b, 0) / arr.length).toFixed(2) : "-";
        $statAvgLatency.textContent = `${avg(performanceStats.latencies)}s`;
        $statAvgTps.textContent = avg(performanceStats.tps);
        $statTotalCount.textContent = performanceStats.count;
    }

    function addToLog(label, latency, tps) {
        const $empty = $benchmarkLog.querySelector(".empty-log");
        if ($empty) $empty.remove();

        const li = document.createElement("li");
        li.className = "log-item";
        li.innerHTML = `
            <span class="log-id">${label}</span>
            <span class="log-stats">${latency}s · ${tps} t/s</span>
            <span class="log-mode">HYBRID</span>
        `;
        $benchmarkLog.prepend(li);
    }

    // -------------------------------------------------------------------
    // Analyse a single ticket
    // -------------------------------------------------------------------
    async function analyzeSingle() {
        if (!activeTicketId) return;
        $btnAnalyze.disabled = true;
        $analysisLoading.classList.remove("hidden");
        $analysisCard.classList.add("hidden");

        try {
            const data = await api(`/api/tickets/${activeTicketId}/analyze`, "POST");
            // Update local ticket
            const t = tickets.find(x => x.ticket_id === activeTicketId);
            if (t) t.analysis = data.analysis;

            showAnalysis(data.analysis);
            toast(`Ticket ${activeTicketId} analysed successfully`, "success");
            renderTicketList();
        } catch (err) {
            toast("Analysis failed", "error");
        } finally {
            $btnAnalyze.disabled = false;
            $analysisLoading.classList.add("hidden");
        }
    }

    // -------------------------------------------------------------------
    // Benchmarking
    // -------------------------------------------------------------------
    async function runBenchmark() {
        $btnRunBenchmark.disabled = true;
        $btnRunBenchmark.innerHTML = '<span class="btn-icon">⏳</span> Running...';
        toast("Sustained benchmark started...", "info");

        // Take 5 random un-analysed tickets
        const pool = tickets.filter(t => !t.analysis).slice(0, 5);
        if (pool.length === 0) {
            toast("No fresh tickets to benchmark. Try refreshing.", "warning");
            $btnRunBenchmark.disabled = false;
            $btnRunBenchmark.innerHTML = '<span class="btn-icon">🚀</span> Run Stress Test';
            return;
        }

        for (const t of pool) {
            try {
                const data = await api(`/api/tickets/${t.ticket_id}/analyze`, "POST");
                t.analysis = data.analysis;
                if (data.analysis._performance) {
                    const p = data.analysis._performance;
                    const latency = (p.total_duration / 1e9).toFixed(1);
                    const tps = (p.eval_count / (p.eval_duration / 1e9)).toFixed(2);
                    recordMetric(parseFloat(latency), parseFloat(tps));
                    addToLog(t.ticket_id, latency, tps);
                }
            } catch (e) {
                console.error(e);
            }
        }

        renderTicketList();
        toast("Benchmark complete!", "success");
        $btnRunBenchmark.disabled = false;
        $btnRunBenchmark.innerHTML = '<span class="btn-icon">🚀</span> Run Stress Test';
    }

    // -------------------------------------------------------------------
    // Initialise
    // -------------------------------------------------------------------
    async function init() {
        // Load tickets
        try {
            tickets = await api("/api/tickets");
            renderTicketList();
        } catch {
            toast("Failed to load tickets", "error");
        }

        // Health check
        const checkHealth = async () => {
            try {
                const data = await api("/api/health");
                if (data.ollama_available) {
                    $ollamaStatus.className = "status-badge online";
                    $ollamaStatus.querySelector(".status-text").textContent = `Ollama (${data.ollama_models.length} model${data.ollama_models.length !== 1 ? "s" : ""})`;
                } else {
                    $ollamaStatus.className = "status-badge offline";
                    $ollamaStatus.querySelector(".status-text").textContent = "Ollama offline";
                }
            } catch {
                $ollamaStatus.className = "status-badge offline";
                $ollamaStatus.querySelector(".status-text").textContent = "Service error";
            }
        };

        checkHealth();
        setInterval(checkHealth, 30000);

        // Event listeners
        $searchInput.addEventListener("input", renderTicketList);
        $filterPriority.addEventListener("change", renderTicketList);
        $filterState.addEventListener("change", renderTicketList);
        $btnAnalyze.addEventListener("click", analyzeSingle);
        $btnAnalyzeAll.addEventListener("click", () => toast("Use Benchmarks for advanced testing", "info"));
        
        $btnBenchmarks.addEventListener("click", () => $benchmarkModal.classList.remove("hidden"));
        $btnCloseModal.addEventListener("click", () => $benchmarkModal.classList.add("hidden"));
        $btnRunBenchmark.addEventListener("click", runBenchmark);

        // Close modal on outside click
        window.addEventListener("click", (e) => {
            if (e.target === $benchmarkModal) $benchmarkModal.classList.add("hidden");
        });
    }

    init();
})();
