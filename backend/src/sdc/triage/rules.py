"""Deterministic keyword baseline.

Useful as (a) an offline fallback when the model is unavailable and (b) the baseline the LLM
triager has to beat on the golden set. Not every break type needs an agent.
"""

from sdc.domain.models import BreakType, Severity, TradeBreak, TriageResult

_KEYWORDS: dict[BreakType, tuple[str, ...]] = {
    BreakType.SSI_MISMATCH: ("ssi", "settlement instruction", "custodian account"),
    BreakType.ALLOCATION: ("allocation", "sub-account", "block trade"),
    BreakType.PRICE_QUANTITY_MISMATCH: ("price", "quantity", "does not match"),
    BreakType.UNMATCHED_CONFIRMATION: ("not affirmed", "unmatched", "confirmation missing"),
    BreakType.CORPORATE_ACTION: ("dividend", "split", "merger", "corporate action"),
    BreakType.INSUFFICIENT_SECURITIES: ("insufficient", "shortfall", "lacks stock"),
}

_NEXT_STEP: dict[BreakType, str] = {
    BreakType.SSI_MISMATCH: "Compare SSI with counterparty instruction; draft email for approval.",
    BreakType.ALLOCATION: "Re-run allocation rules against the block and fix sub-account splits.",
    BreakType.PRICE_QUANTITY_MISMATCH: "Compare booked trade with confirmation; explain the delta.",
    BreakType.UNMATCHED_CONFIRMATION: "Chase counterparty for affirmation.",
    BreakType.CORPORATE_ACTION: "Retrieve corporate-action notice and SOP; assess entitlement.",
    BreakType.INSUFFICIENT_SECURITIES: "Alert desk for funding/borrow decision (human decision).",
    BreakType.UNKNOWN: "Escalate to a senior analyst.",
}

_SEVERITY: dict[BreakType, Severity] = {
    BreakType.INSUFFICIENT_SECURITIES: Severity.HIGH,
    BreakType.CORPORATE_ACTION: Severity.HIGH,
    BreakType.UNKNOWN: Severity.HIGH,
}


class RuleBasedTriager:
    engine = "rules"

    def triage(self, trade_break: TradeBreak) -> TriageResult:
        text = trade_break.description.lower()
        scores = {bt: sum(kw in text for kw in kws) for bt, kws in _KEYWORDS.items()}
        best, hits = max(scores.items(), key=lambda kv: kv[1])
        break_type = best if hits else BreakType.UNKNOWN
        confidence = 0.0 if not hits else min(0.5 + 0.2 * hits, 0.9)
        return TriageResult(
            break_type=break_type,
            severity=_SEVERITY.get(break_type, Severity.MEDIUM),
            missing_fields=[],
            next_step=_NEXT_STEP[break_type],
            confidence=confidence,
            engine=self.engine,
        )
