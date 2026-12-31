"""Domain models for trade breaks and triage results."""

from datetime import date
from enum import StrEnum

from pydantic import BaseModel, Field


class BreakType(StrEnum):
    """The six break types the Northbridge desk sees (see project brief, section 1)."""

    SSI_MISMATCH = "ssi_mismatch"
    ALLOCATION = "allocation"
    PRICE_QUANTITY_MISMATCH = "price_quantity_mismatch"
    UNMATCHED_CONFIRMATION = "unmatched_confirmation"
    CORPORATE_ACTION = "corporate_action"
    INSUFFICIENT_SECURITIES = "insufficient_securities"
    UNKNOWN = "unknown"


class Severity(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class TradeBreak(BaseModel):
    """A trade whose firm record and counterparty record disagree."""

    break_id: str
    trade_id: str
    counterparty_id: str
    settlement_date: date
    description: str = Field(description="Free-text description from the ops ticket or email")
    reported_type: BreakType | None = Field(
        default=None, description="Type tagged by the analyst, if any (used as eval label)"
    )


class Trade(BaseModel):
    trade_id: str
    isin: str
    side: str
    quantity: int
    price: float
    counterparty_id: str
    trade_date: date
    settlement_date: date


class StandingSettlementInstruction(BaseModel):
    """SSI reference record. Classified confidential: never log ``account_number``."""

    counterparty_id: str
    counterparty_name: str
    custodian_bic: str
    account_number: str
    currency: str


class TriageResult(BaseModel):
    """Structured triage output (increment 2.1 contract)."""

    break_type: BreakType
    severity: Severity
    missing_fields: list[str] = Field(default_factory=list)
    next_step: str
    confidence: float = Field(ge=0.0, le=1.0)
    engine: str = Field(description="Which triager produced this result, e.g. 'rules'")
