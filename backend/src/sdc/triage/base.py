from typing import Protocol

from sdc.domain.models import TradeBreak, TriageResult


class Triager(Protocol):
    """Anything that turns a break into a structured ``TriageResult``."""

    def triage(self, trade_break: TradeBreak) -> TriageResult: ...
