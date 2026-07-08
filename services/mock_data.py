"""
Mock ServiceNow Service Catalog ticket data.
Provides realistic sample tickets covering a variety of IT support categories.
"""

import random
from datetime import datetime, timedelta


def _random_date(start_days_ago=30, end_days_ago=0):
    """Return an ISO-formatted date string within the given window."""
    delta = timedelta(days=random.randint(end_days_ago, start_days_ago))
    dt = datetime.now() - delta
    return dt.strftime("%Y-%m-%d %H:%M:%S")


MOCK_TICKETS = [
    {
        "ticket_id": "SCTASK0010001",
        "short_description": "VPN connection dropping intermittently",
        "description": (
            "Multiple users in the finance department are reporting that the "
            "corporate VPN disconnects every 10-15 minutes during peak hours. "
            "The issue started after the latest firewall firmware update on "
            "Friday. Users are unable to access internal file shares and SAP "
            "when the VPN drops. This is causing significant productivity loss "
            "and the CFO has escalated this as a P1 issue."
        ),
        "category": "Network",
        "priority": "1 - Critical",
        "state": "Open",
        "opened_by": "John Mitchell",
        "opened_at": _random_date(5, 2),
    },
    {
        "ticket_id": "SCTASK0010002",
        "short_description": "Oracle database replication lag on prod cluster",
        "description": (
            "The Oracle RAC production database is showing replication lag of "
            "over 45 minutes between primary and standby nodes. Alert "
            "thresholds were breached at 03:00 AM. Archive log shipping "
            "appears to be stalling. This is a DR risk as the standby is "
            "significantly behind the primary. DBA team needs to investigate "
            "redo log transport and apply processes immediately."
        ),
        "category": "Database",
        "priority": "1 - Critical",
        "state": "Open",
        "opened_by": "Priya Sharma",
        "opened_at": _random_date(3, 1),
    },
    {
        "ticket_id": "SCTASK0010003",
        "short_description": "Password reset request for SAP account",
        "description": (
            "Employee Maria Lopez (Employee ID: EMP-4521) is unable to log "
            "into SAP ERP. She has tried resetting via the self-service "
            "portal but her account appears to be locked after multiple "
            "failed attempts. She needs her password reset and account "
            "unlocked urgently as she has month-end financial reports due."
        ),
        "category": "Access Management",
        "priority": "3 - Moderate",
        "state": "Open",
        "opened_by": "Maria Lopez",
        "opened_at": _random_date(2, 0),
    },
    {
        "ticket_id": "SCTASK0010004",
        "short_description": "Suspicious phishing emails targeting HR department",
        "description": (
            "Several employees in HR have received emails from "
            "'hr-update@company-secure.xyz' requesting them to verify their "
            "credentials on an external link. Two employees have already "
            "clicked the link before reporting. The emails look very "
            "convincing with correct company branding. Need immediate "
            "investigation, potential credential compromise assessment, and "
            "company-wide phishing alert."
        ),
        "category": "Security",
        "priority": "1 - Critical",
        "state": "Open",
        "opened_by": "David Chen",
        "opened_at": _random_date(1, 0),
    },
    {
        "ticket_id": "SCTASK0010005",
        "short_description": "New laptop setup for onboarding employees",
        "description": (
            "Five new employees are joining the marketing department on "
            "Monday. They each need a standard-issue Dell Latitude laptop "
            "configured with Windows 11 Enterprise, Office 365, Adobe "
            "Creative Cloud, Slack, and VPN client. Laptops should be "
            "enrolled in Intune MDM and have BitLocker encryption enabled. "
            "Asset tags and documentation needed."
        ),
        "category": "Hardware",
        "priority": "3 - Moderate",
        "state": "Open",
        "opened_by": "Sarah Williams",
        "opened_at": _random_date(7, 3),
    },
    {
        "ticket_id": "SCTASK0010006",
        "short_description": "Production API gateway returning 503 errors",
        "description": (
            "The Kong API gateway in production has started returning HTTP "
            "503 Service Unavailable errors for approximately 30%% of "
            "requests to the customer-facing order management API. The "
            "upstream microservices appear healthy but the gateway's "
            "connection pool seems exhausted. Customer orders are failing "
            "and the e-commerce team is losing revenue. Need immediate "
            "investigation of gateway configuration and upstream health."
        ),
        "category": "Application",
        "priority": "1 - Critical",
        "state": "In Progress",
        "opened_by": "Alex Turner",
        "opened_at": _random_date(1, 0),
    },
    {
        "ticket_id": "SCTASK0010007",
        "short_description": "AWS EC2 instances running out of disk space",
        "description": (
            "Three production EC2 instances (i-0abc123, i-0def456, "
            "i-0ghi789) in the us-east-1 region are at 94%% disk "
            "utilization. CloudWatch alarms have been firing for the "
            "past 6 hours. The root cause appears to be unrotated "
            "application log files in /var/log/app/. Need immediate "
            "log cleanup, log rotation policy implementation, and "
            "potential EBS volume expansion."
        ),
        "category": "Infrastructure",
        "priority": "2 - High",
        "state": "Open",
        "opened_by": "Kevin Park",
        "opened_at": _random_date(2, 1),
    },
    {
        "ticket_id": "SCTASK0010008",
        "short_description": "SSL certificate expiring in 3 days for main website",
        "description": (
            "The SSL/TLS certificate for www.company.com is expiring on "
            "March 20, 2026. Auto-renewal via Let's Encrypt failed because "
            "the ACME challenge DNS record was not properly configured after "
            "the recent DNS provider migration. If not renewed, customers "
            "will see browser security warnings. Need manual certificate "
            "renewal and fix of the auto-renewal DNS configuration."
        ),
        "category": "Security",
        "priority": "2 - High",
        "state": "Open",
        "opened_by": "Lisa Anderson",
        "opened_at": _random_date(4, 2),
    },
    {
        "ticket_id": "SCTASK0010009",
        "short_description": "Outlook email sync issues on mobile devices",
        "description": (
            "Approximately 50 users have reported that Outlook on their "
            "mobile devices (both iOS and Android) stopped syncing emails "
            "since yesterday morning. Desktop Outlook and OWA are working "
            "fine. The issue appears related to the Exchange ActiveSync "
            "connector. Users are missing important emails and calendar "
            "updates on their phones."
        ),
        "category": "Email",
        "priority": "2 - High",
        "state": "Open",
        "opened_by": "Tom Bradley",
        "opened_at": _random_date(2, 0),
    },
    {
        "ticket_id": "SCTASK0010010",
        "short_description": "Deploy hotfix for payment processing module",
        "description": (
            "A critical bug was identified in the payment processing "
            "module where double-charging occurs on timeout retries. "
            "The development team has prepared hotfix v2.14.3 which "
            "needs to be deployed to production during the next "
            "maintenance window. Requires change approval, deployment "
            "to staging for smoke testing first, then production rollout "
            "with rollback plan."
        ),
        "category": "Application",
        "priority": "1 - Critical",
        "state": "Pending",
        "opened_by": "Rachel Green",
        "opened_at": _random_date(3, 1),
    },
    {
        "ticket_id": "SCTASK0010011",
        "short_description": "Network printer not responding on 3rd floor",
        "description": (
            "The HP LaserJet MFP M634 on the 3rd floor (asset tag "
            "PRN-3F-001) has been offline since this morning. The printer "
            "shows a 'Paper Jam' error on the display but no paper is "
            "actually jammed. Power cycling has been attempted twice with "
            "no success. 15+ employees on the floor depend on this printer."
        ),
        "category": "Hardware",
        "priority": "3 - Moderate",
        "state": "Open",
        "opened_by": "Mike Johnson",
        "opened_at": _random_date(1, 0),
    },
    {
        "ticket_id": "SCTASK0010012",
        "short_description": "MySQL slow queries impacting reporting dashboard",
        "description": (
            "The executive reporting dashboard is taking over 2 minutes "
            "to load due to slow MySQL queries on the analytics database. "
            "The slow query log shows full table scans on the "
            "'transactions' table (450M rows) without proper indexing. "
            "The quarterly board meeting is tomorrow and the CFO needs "
            "these reports. Need query optimization and index creation."
        ),
        "category": "Database",
        "priority": "2 - High",
        "state": "Open",
        "opened_by": "Jennifer Wu",
        "opened_at": _random_date(2, 0),
    },
    {
        "ticket_id": "SCTASK0010013",
        "short_description": "Request for Adobe Creative Cloud license",
        "description": (
            "New hire in the design team (Emma Davis, EMP-6103) needs "
            "an Adobe Creative Cloud Enterprise license provisioned. "
            "She specifically needs Photoshop, Illustrator, InDesign, "
            "and Premiere Pro. Manager approval has been obtained "
            "(approved by James Wilson, Design Director). Please assign "
            "from the existing license pool."
        ),
        "category": "Software",
        "priority": "4 - Low",
        "state": "Open",
        "opened_by": "Emma Davis",
        "opened_at": _random_date(5, 3),
    },
    {
        "ticket_id": "SCTASK0010014",
        "short_description": "Kubernetes pod crash loops in staging environment",
        "description": (
            "The 'order-service' deployment in the staging Kubernetes "
            "cluster is experiencing CrashLoopBackOff. The pod logs show "
            "OOMKilled errors — the container is exceeding its 512Mi "
            "memory limit during startup. This is blocking the QA team "
            "from testing the upcoming release. Need memory limit "
            "adjustment and investigation of the memory leak."
        ),
        "category": "Infrastructure",
        "priority": "2 - High",
        "state": "Open",
        "opened_by": "Carlos Rivera",
        "opened_at": _random_date(1, 0),
    },
    {
        "ticket_id": "SCTASK0010015",
        "short_description": "Unauthorized access attempt detected on admin portal",
        "description": (
            "The SIEM system has detected 847 failed login attempts on "
            "the admin portal from IP 185.234.xx.xx (geo: Eastern Europe) "
            "over the past 4 hours. The attempts are using a dictionary "
            "attack pattern against multiple admin usernames. While no "
            "successful login has occurred yet, the rate is increasing. "
            "Need immediate IP blocking, admin password rotation, and "
            "MFA enforcement review."
        ),
        "category": "Security",
        "priority": "1 - Critical",
        "state": "In Progress",
        "opened_by": "SOC Analyst - Auto",
        "opened_at": _random_date(0, 0),
    },
]


def get_all_tickets():
    """Return a copy of all mock tickets."""
    return [dict(t) for t in MOCK_TICKETS]


def get_ticket_by_id(ticket_id: str):
    """Return a single ticket by its ID, or None."""
    for t in MOCK_TICKETS:
        if t["ticket_id"] == ticket_id:
            return dict(t)
    return None
