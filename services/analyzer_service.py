"""
Analyzer service — uses the LLM to summarize tickets and route them to teams.
Includes a keyword-based fallback when Ollama is unavailable.
"""

from config import TEAMS, TEAM_MAP
from services.llm_service import ollama_client, OllamaUnavailableError

# -------------------------------------------------------------------------
# LLM-based analysis
# -------------------------------------------------------------------------

SYSTEM_PROMPT = """Return ONLY valid JSON. Keys: "summary" (2 sentences), "category" (Network/Database/Application/Security/Infrastructure/Help Desk), "team" (Network Operations/Database Administration/Application Support/Security Operations/Infrastructure & Cloud/Help Desk), "priority_justification" (1 sentence), "suggested_actions" (3 short items), "resolution_suggestion" (a specific step-by-step resolution plan in 3-4 sentences)."""


def _build_ticket_prompt(ticket: dict) -> str:
    """Build a concise user prompt from a ticket dict."""
    return f"""Ticket: {ticket['short_description']}
Priority: {ticket['priority']}
Description: {ticket['description'][:300]}

Analyse and return JSON."""


def analyze_ticket_llm(ticket: dict) -> dict:
    """Analyse a ticket using the Ollama LLM."""
    prompt = _build_ticket_prompt(ticket)
    result = ollama_client.generate_json(prompt, system_prompt=SYSTEM_PROMPT)

    # Normalise the team name
    if "team" in result and not result.get("parse_error"):
        result["team"] = _normalise_team(result["team"])
        result["method"] = "llm"
    return result


# -------------------------------------------------------------------------
# Keyword-based fallback
# -------------------------------------------------------------------------

def analyze_ticket_fallback(ticket: dict) -> dict:
    """Rule-based analysis when the LLM is unavailable."""
    text = (
        f"{ticket['short_description']} {ticket['description']} "
        f"{ticket['category']}"
    ).lower()

    # Score each team by keyword hits
    scores = {}
    for team_cfg in TEAMS:
        score = sum(1 for kw in team_cfg["keywords"] if kw in text)
        scores[team_cfg["id"]] = score

    best_team_id = max(scores, key=scores.get)  # type: ignore[arg-type]
    best_team = TEAM_MAP.get(best_team_id, "Help Desk")

    # Build a simple extractive summary
    desc = str(ticket.get("description", ""))
    sentences = [s.strip() for s in desc.replace(". ", ".\n").split("\n") if s.strip()]
    first_two = [sentences[i] for i in range(min(2, len(sentences)))]
    summary = ". ".join(first_two) + ("." if sentences else "")

    # Build a resolution suggestion based on team
    resolution_map = {
        "Network Operations": f"1. Check recent network changes or firmware updates. 2. Review firewall and routing configurations. 3. Run connectivity diagnostics (ping, traceroute). 4. Escalate to network engineering if issue persists.",
        "Database Administration": f"1. Check database logs for errors or warnings. 2. Review recent schema changes or migrations. 3. Analyse slow queries and indexing. 4. Verify replication and backup health.",
        "Application Support": f"1. Review application logs for errors or exceptions. 2. Check recent deployments or config changes. 3. Test the affected functionality in staging. 4. Roll back to previous stable version if needed.",
        "Security Operations": f"1. Isolate affected systems immediately. 2. Collect forensic evidence and review SIEM alerts. 3. Block malicious IPs and rotate compromised credentials. 4. Notify stakeholders and conduct post-incident review.",
        "Infrastructure & Cloud": f"1. Check resource utilisation (CPU, memory, disk). 2. Review cloud provider alerts and health dashboards. 3. Scale resources or clean up storage as needed. 4. Implement monitoring and auto-scaling policies.",
        "Help Desk": f"1. Verify user identity and account details. 2. Follow standard operating procedure for the request type. 3. Complete the request and document the resolution. 4. Follow up with the user to confirm satisfaction.",
    }

    return {
        "summary": summary,
        "category": ticket["category"],
        "team": best_team,
        "priority_justification": (
            f"Ticket is marked as {ticket['priority']}. "
            f"Category '{ticket['category']}' matched team '{best_team}' "
            f"with {scores[best_team_id]} keyword hits."
        ),
        "suggested_actions": [
            "Review the ticket description for full context",
            f"Assign to {best_team} for further investigation",
            "Update the ticket state to In Progress",
        ],
        "resolution_suggestion": resolution_map.get(
            best_team,
            "1. Investigate the reported issue. 2. Identify root cause. 3. Apply fix and verify. 4. Document resolution."
        ),
        "method": "fallback",
    }


# -------------------------------------------------------------------------
# Public API
# -------------------------------------------------------------------------

def analyze_ticket(ticket: dict) -> dict:
    """Analyse a single ticket. Uses LLM if available, else falls back."""
    try:
        result = analyze_ticket_llm(ticket)
        if result.get("parse_error"):
            # LLM returned unparseable output — use fallback
            perf = result.get("_performance")
            result = analyze_ticket_fallback(ticket)
            result["method"] = "fallback (LLM parse error)"
            if perf:
                result["_performance"] = perf
        return result
    except OllamaUnavailableError:
        result = analyze_ticket_fallback(ticket)
        result["method"] = "fallback (Ollama unavailable)"
        return result


def _normalise_team(team_name: str) -> str:
    """Map a free-form team name from the LLM to our canonical names."""
    lower = team_name.lower()
    for team_cfg in TEAMS:
        if team_cfg["id"] in lower or team_cfg["name"].lower() in lower:
            return team_cfg["name"]
    # Partial-match fallback
    for team_cfg in TEAMS:
        for kw in team_cfg["name"].lower().split():
            if kw in lower and kw not in ("&", "and"):
                return team_cfg["name"]
    return team_name  # Return as-is if no match
