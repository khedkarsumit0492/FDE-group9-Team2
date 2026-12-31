"""Agent graph - increment 2.6 (TODO).

Nodes: intake -> classify -> extract -> retrieve_sop -> lookup -> propose -> approve -> act -> log
Requirements: typed state (``state.py``), checkpointer, step budget, clean termination, and an
interrupt before any counterparty email or write (increment 2.8).
"""

MAX_STEPS = 12
NODE_ORDER = (
    "intake",
    "classify",
    "extract",
    "retrieve_sop",
    "lookup",
    "propose",
    "approve",
    "act",
    "log",
)


def build_graph():  # pragma: no cover - implemented in Sprint 2
    raise NotImplementedError("Build the LangGraph StateGraph here in increment 2.6")
