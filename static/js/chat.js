/* ==========================================================================
   AI Chat Interface — SC Ticket Assistant
   ========================================================================== */

(function () {
    "use strict";

    // -------------------------------------------------------------------
    // DOM refs
    // -------------------------------------------------------------------
    const $chatMessages    = document.getElementById("chat-messages");
    const $chatInput       = document.getElementById("chat-input");
    const $btnSend         = document.getElementById("btn-send");
    const $ollamaStatus    = document.getElementById("ollama-status");
    const $toastContainer  = document.getElementById("toast-container");
    const $chatPerf        = document.getElementById("chat-perf");
    const $chatLatency     = document.getElementById("chat-latency");
    const $chatTps         = document.getElementById("chat-tps");

    // -------------------------------------------------------------------
    // State
    // -------------------------------------------------------------------
    let chatHistory = [];
    let isWaiting = false;

    // -------------------------------------------------------------------
    // API helpers
    // -------------------------------------------------------------------
    async function api(path, method = "GET", body = null) {
        try {
            const options = { method };
            if (body) {
                options.headers = { "Content-Type": "application/json" };
                options.body = JSON.stringify(body);
            }
            const res = await fetch(path, options);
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
    // Message rendering
    // -------------------------------------------------------------------
    function addMessage(role, content) {
        const el = document.createElement("div");
        el.className = `message ${role}`;
        
        const contentEl = document.createElement("div");
        contentEl.className = "message-content";
        
        // Simple markdown-ish bolding
        const formatted = content.replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>");
        contentEl.innerHTML = `<p>${formatted.replace(/\n/g, "<br>")}</p>`;
        
        el.appendChild(contentEl);
        $chatMessages.appendChild(el);
        
        // Scroll to bottom
        $chatMessages.scrollTop = $chatMessages.scrollHeight;
    }

    function showLoading() {
        const el = document.createElement("div");
        el.id = "chat-loading";
        el.className = "message assistant loading";
        el.innerHTML = `
            <div class="message-content">
                <div class="typing-indicator"><span></span><span></span><span></span></div>
            </div>`;
        $chatMessages.appendChild(el);
        $chatMessages.scrollTop = $chatMessages.scrollHeight;
    }

    function hideLoading() {
        const el = document.getElementById("chat-loading");
        if (el) el.remove();
    }

    // -------------------------------------------------------------------
    // Send message
    // -------------------------------------------------------------------
    async function sendMessage() {
        const message = $chatInput.value.trim();
        if (!message || isWaiting) return;

        $chatInput.value = "";
        $chatInput.style.height = "auto";
        $btnSend.disabled = true;
        isWaiting = true;

        // Add to UI
        addMessage("user", message);
        showLoading();

        try {
            const data = await api("/api/chat", "POST", {
                message,
                history: chatHistory
            });

            hideLoading();
            addMessage("assistant", data.response);

            // Update history
            chatHistory.push({ role: "user", content: message });
            chatHistory.push({ role: "assistant", content: data.response });

            // Show performance
            if (data._performance) {
                const p = data._performance;
                const latency = (p.total_duration / 1e9).toFixed(1);
                const tps = (p.eval_count / (p.eval_duration / 1e9)).toFixed(1);
                
                $chatLatency.textContent = `${latency}s`;
                $chatTps.textContent = `${tps}`;
                $chatPerf.classList.remove("hidden");
            }

        } catch (err) {
            hideLoading();
            toast("Failed to get response from Mistral", "error");
        } finally {
            isWaiting = false;
            $btnSend.disabled = false;
            $chatInput.focus();
        }
    }

    // -------------------------------------------------------------------
    // Health check
    // -------------------------------------------------------------------
    async function checkHealth() {
        try {
            const data = await api("/api/health");
            if (data.ollama_available) {
                $ollamaStatus.className = "status-badge online";
                $ollamaStatus.querySelector(".status-text").textContent = "Mistral Online";
            } else {
                $ollamaStatus.className = "status-badge offline";
                $ollamaStatus.querySelector(".status-text").textContent = "LLM Offline";
            }
        } catch {
            $ollamaStatus.className = "status-badge offline";
        }
    }

    // -------------------------------------------------------------------
    // Initialise
    // -------------------------------------------------------------------
    function init() {
        // Auto-expand textarea
        $chatInput.addEventListener("input", () => {
            $chatInput.style.height = "auto";
            $chatInput.style.height = ($chatInput.scrollHeight) + "px";
        });

        // Enter to send
        $chatInput.addEventListener("keydown", (e) => {
            if (e.key === "Enter" && !e.shiftKey) {
                e.preventDefault();
                sendMessage();
            }
        });

        $btnSend.addEventListener("click", sendMessage);

        checkHealth();
        setInterval(checkHealth, 15000);
        
        $chatInput.focus();
    }

    init();
})();
