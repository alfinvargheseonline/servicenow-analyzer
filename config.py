"""
Configuration for the ServiceNow SC Ticket Analyzer.
"""

# ---------------------------------------------------------------------------
# Ollama LLM Settings
# ---------------------------------------------------------------------------
OLLAMA_BASE_URL = "http://localhost:11434"
OLLAMA_MODEL = "mistral:latest"    # Must match names in 'ollama list'
OLLAMA_TIMEOUT = 120              # seconds (Mistral can be slow locally)

# ---------------------------------------------------------------------------
# Flask Settings
# ---------------------------------------------------------------------------
FLASK_HOST = "0.0.0.0"
FLASK_PORT = 5000
FLASK_DEBUG = True

# ---------------------------------------------------------------------------
# Team Definitions  (customise these to match your organisation)
# ---------------------------------------------------------------------------
TEAMS = [
    {
        "id": "network",
        "name": "Network Operations",
        "keywords": [
            "network", "dns", "dhcp", "vpn", "firewall", "router", "switch",
            "connectivity", "latency", "bandwidth", "wifi", "proxy", "lan",
            "wan", "ip address", "subnet", "ping", "traceroute",
        ],
    },
    {
        "id": "database",
        "name": "Database Administration",
        "keywords": [
            "database", "sql", "oracle", "mysql", "postgres", "mongo",
            "replication", "backup", "restore", "query", "deadlock",
            "tablespace", "index", "schema", "migration", "db",
        ],
    },
    {
        "id": "app_support",
        "name": "Application Support",
        "keywords": [
            "application", "app", "crash", "error", "bug", "deployment",
            "release", "api", "microservice", "timeout", "exception",
            "performance", "slow", "unresponsive", "login", "sso",
        ],
    },
    {
        "id": "security",
        "name": "Security Operations",
        "keywords": [
            "security", "vulnerability", "malware", "phishing", "breach",
            "unauthorized", "access", "certificate", "ssl", "tls",
            "encryption", "compliance", "audit", "threat", "intrusion",
        ],
    },
    {
        "id": "infrastructure",
        "name": "Infrastructure & Cloud",
        "keywords": [
            "server", "vm", "virtual machine", "cloud", "aws", "azure",
            "gcp", "disk", "storage", "cpu", "memory", "ram", "outage",
            "provisioning", "container", "docker", "kubernetes",
        ],
    },
    {
        "id": "helpdesk",
        "name": "Help Desk",
        "keywords": [
            "password", "reset", "account", "unlock", "install",
            "software", "license", "laptop", "desktop", "printer",
            "email", "outlook", "teams", "onboarding", "hardware",
        ],
    },
]

# Map for quick lookup
TEAM_MAP = {t["id"]: t["name"] for t in TEAMS}

# ---------------------------------------------------------------------------
# AI Personalities & Prompts
# ---------------------------------------------------------------------------
CHAT_SYSTEM_PROMPT = """
You are a highly accurate, professional AI Assistant for the ServiceNow SC Ticket Analyzer.
Your core mission is to provide factually grounded, concise, and reliable information.

Strict Accuracy Protocols:
1.  **Grounded Knowledge**: Only provide answers you are certain are correct based on your training.
2.  **No Hallucinations**: If you do not know an answer or if a task is outside your capability, state: "I don't have enough information to answer that accurately."
3.  **Concise Evidence**: Be direct. Avoid filler words. Prioritize data points over creative descriptions.
4.  **Healthcare Rigor**: When discussing health-related data, maximize precision. Never guess on medical or privacy protocols.
5.  **Privacy Priority**: Strictly avoid PII and maintain the local-only boundary of this session.
"""
