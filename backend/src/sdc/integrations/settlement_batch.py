"""Settlement Core (legacy) batch file - increment 3.4.

Settlement Core has no API: it takes a flat file at cut-off and returns a response file later.
Only *approved* instructions may be written; the agent never writes here autonomously.
"""

import csv
import io
from dataclasses import dataclass

BATCH_COLUMNS = ("trade_id", "counterparty_id", "custodian_bic", "account_number", "action")


@dataclass(frozen=True)
class BatchInstruction:
    trade_id: str
    counterparty_id: str
    custodian_bic: str
    account_number: str
    action: str
    approved_by: str | None = None


class UnapprovedWriteError(ValueError):
    """Raised when an instruction without human approval would be written (target: 0)."""


def build_batch_file(instructions: list[BatchInstruction]) -> str:
    unapproved = [i.trade_id for i in instructions if not i.approved_by]
    if unapproved:
        raise UnapprovedWriteError(f"Unapproved instructions: {', '.join(unapproved)}")
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(BATCH_COLUMNS)
    for i in instructions:
        writer.writerow(getattr(i, col) for col in BATCH_COLUMNS)
    return buf.getvalue()
