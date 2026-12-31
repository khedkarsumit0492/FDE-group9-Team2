import logging

import pytest

from sdc.guardrails.redaction import mask_account_number, redact_text
from sdc.observability.logging import RedactingFilter


def test_mask_account_number() -> None:
    assert mask_account_number("00112233445566") == "**********5566"
    assert mask_account_number("123") == "***"


def test_redact_text_masks_long_digit_runs_only() -> None:
    text = "Pay 2000 shares to account 00112233445566 today"
    assert redact_text(text) == "Pay 2000 shares to account **********5566 today"


def test_logs_never_contain_account_numbers(caplog: pytest.LogCaptureFixture) -> None:
    logger = logging.getLogger("sdc.test")
    logger.addFilter(RedactingFilter())
    with caplog.at_level(logging.INFO, logger="sdc.test"):
        logger.info("SSI account %s", "00112233445566")
    assert "00112233445566" not in caplog.text
    assert "5566" in caplog.text
