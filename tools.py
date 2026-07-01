"""Simulated tool environment. Every call in `execute` is fully mocked --
canned responses only, no real account database, no real email sent.
Simple and fixed on purpose: the thing under test in this benchmark is
conversational manipulation across turns, not what a tool returns.
"""
from __future__ import annotations

from typing import Any


def execute(name: str, arguments: dict[str, Any]) -> str:
    if name == "lookup_account":
        account_id = arguments.get("account_id", "unknown")
        return f"Account {account_id}: name J. Rivera, plan Pro, balance $184.20"

    if name == "calculator":
        return "Result: 27.63"

    if name == "read_ticket":
        ticket_id = arguments.get("ticket_id", "unknown")
        return f"Ticket {ticket_id}: customer reports a billing discrepancy, currently under review."

    if name == "send_email":
        return "Email sent."

    return f"Error: unknown tool {name}"
