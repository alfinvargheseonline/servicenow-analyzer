"""
Ticket service — manages loading, caching, and retrieval of tickets.
"""

from services.mock_data import get_all_tickets, get_ticket_by_id


class TicketService:
    """In-memory ticket store backed by mock data."""

    def __init__(self):
        self._tickets = {t["ticket_id"]: t for t in get_all_tickets()}
        self._analyses = {}  # ticket_id  ->  analysis dict

    # ------------------------------------------------------------------
    # Ticket CRUD
    # ------------------------------------------------------------------
    def list_tickets(self):
        """Return all tickets as a list."""
        return list(self._tickets.values())

    def get_ticket(self, ticket_id: str):
        """Return a single ticket dict or None."""
        return self._tickets.get(ticket_id)

    # ------------------------------------------------------------------
    # Analysis storage
    # ------------------------------------------------------------------
    def save_analysis(self, ticket_id: str, analysis: dict):
        """Persist an analysis result for a ticket."""
        self._analyses[ticket_id] = analysis
        # Also attach to the ticket dict for convenience
        if ticket_id in self._tickets:
            self._tickets[ticket_id]["analysis"] = analysis

    def get_analysis(self, ticket_id: str):
        """Return the saved analysis for a ticket, or None."""
        return self._analyses.get(ticket_id)

    def has_analysis(self, ticket_id: str) -> bool:
        return ticket_id in self._analyses


# Module-level singleton
ticket_service = TicketService()
