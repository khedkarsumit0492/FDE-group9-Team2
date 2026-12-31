"""Typed agent state shared by every node."""

from typing import TypedDict

from sdc.domain.models import TradeBreak, TriageResult


class AgentState(TypedDict, total=False):
    trade_break: TradeBreak
    triage: TriageResult
    sop_citations: list[str]
    lookups: dict[str, object]
    proposal: str
    draft_message: str
    approval: str  # "approved" | "edited" | "rejected"
    steps: int  # enforce a step budget
    log: list[str]
