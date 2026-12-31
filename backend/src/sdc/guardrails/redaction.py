"""Redaction helpers so account numbers never appear in logs or traces (increment 3.7)."""

import re

# Long digit runs (10-18 digits) are treated as account numbers.
_ACCOUNT_RE = re.compile(r"\b\d{10,18}\b")


def mask_account_number(value: str, visible: int = 4) -> str:
    if len(value) <= visible:
        return "*" * len(value)
    return "*" * (len(value) - visible) + value[-visible:]


def redact_text(text: str) -> str:
    """Mask every account-number-like token in free text."""
    return _ACCOUNT_RE.sub(lambda m: mask_account_number(m.group()), text)
