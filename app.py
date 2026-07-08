"""
ServiceNow SC Ticket Analyzer — Flask Application
"""

import sys
import os

# Ensure project root is on the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import Flask, jsonify, request, render_template, redirect, url_for
from config import FLASK_HOST, FLASK_PORT, FLASK_DEBUG, TEAMS, CHAT_SYSTEM_PROMPT
from services.ticket_service import ticket_service
from services.analyzer_service import analyze_ticket
from services.llm_service import ollama_client

app = Flask(__name__)


# ======================================================================
# Pages
# ======================================================================

@app.route("/")
def index():
    """Serve the main dashboard page."""
    return render_template("index.html", page="analyzer")


@app.route("/chat")
def chat_page():
    """Render the ChatGPT-like interaction page."""
    return render_template("chat.html", page="chat")


# ======================================================================
# API — Health
# ======================================================================

@app.route("/api/health")
def health():
    ollama_ok = ollama_client.is_available()
    models = ollama_client.list_models() if ollama_ok else []
    return jsonify({
        "status": "ok",
        "ollama_available": ollama_ok,
        "ollama_models": models,
        "ticket_count": len(ticket_service.list_tickets()),
    })


# ======================================================================
# API — Tickets
# ======================================================================

@app.route("/api/tickets")
def list_tickets():
    return jsonify(ticket_service.list_tickets())


@app.route("/api/tickets/<ticket_id>")
def get_ticket(ticket_id):
    ticket = ticket_service.get_ticket(ticket_id)
    if not ticket:
        return jsonify({"error": "Ticket not found"}), 404
    return jsonify(ticket)


# ======================================================================
# API — Analysis
# ======================================================================

@app.route("/api/tickets/<ticket_id>/analyze", methods=["POST"])
def analyze_single(ticket_id):
    ticket = ticket_service.get_ticket(ticket_id)
    if not ticket:
        return jsonify({"error": "Ticket not found"}), 404

    # Check if already analysed (allow re-analysis with ?force=1)
    force = request.args.get("force", "0") == "1"
    if ticket_service.has_analysis(ticket_id) and not force:
        return jsonify({
            "ticket_id": ticket_id,
            "analysis": ticket_service.get_analysis(ticket_id),
            "cached": True,
        })

    analysis = analyze_ticket(ticket)
    ticket_service.save_analysis(ticket_id, analysis)
    return jsonify({
        "ticket_id": ticket_id,
        "analysis": analysis,
        "cached": False,
    })


@app.route("/api/analyze-all", methods=["POST"])
def analyze_all():
    """Bulk-analyse every ticket."""
    results = []
    for ticket in ticket_service.list_tickets():
        tid = ticket["ticket_id"]
        if ticket_service.has_analysis(tid):
            results.append({
                "ticket_id": tid,
                "analysis": ticket_service.get_analysis(tid),
                "cached": True,
            })
        else:
            analysis = analyze_ticket(ticket)
            ticket_service.save_analysis(tid, analysis)
            results.append({
                "ticket_id": tid,
                "analysis": analysis,
                "cached": False,
            })
    return jsonify(results)


# ======================================================================
# API — Teams
# ======================================================================

@app.route("/api/teams")
def list_teams():
    return jsonify(TEAMS)


# ======================================================================
# Run
# ======================================================================

@app.route("/api/chat", methods=["POST"])
def api_chat():
    """Handle general LLM chat interaction."""
    data = request.json or {}
    message = data.get("message", "")
    history = data.get("history", [])

    if not message:
        return jsonify({"error": "No message provided"}), 400

    # Build prompt with history for context
    context = ""
    for entry in history[-5:]:  # Last 5 turns for context
        role = "User" if entry["role"] == "user" else "Assistant"
        context += f"{role}: {entry['content']}\n"
    
    prompt = f"{context}User: {message}\nAssistant:"
    
    # Use the system prompt for chat mode
    try:
        result = ollama_client.generate(prompt, system_prompt=CHAT_SYSTEM_PROMPT)
        return jsonify({
            "response": result["response"],
            "_performance": result["_performance"]
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    print("\n🚀  ServiceNow SC Ticket Analyzer")
    print(f"   Dashboard → http://localhost:{FLASK_PORT}")
    ollama_ok = ollama_client.is_available()
    print(f"   Ollama    → {'✅ Connected' if ollama_ok else '⚠️  Not available (using fallback)'}")
    print()
    app.run(host=FLASK_HOST, port=FLASK_PORT, debug=FLASK_DEBUG)
