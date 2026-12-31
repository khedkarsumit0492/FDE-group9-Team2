import pytest

from sdc.integrations.settlement_batch import (
    BatchInstruction,
    UnapprovedWriteError,
    build_batch_file,
)


def _instruction(approved_by: str | None) -> BatchInstruction:
    return BatchInstruction(
        "TRD-1001", "CP-001", "FAKEINBBXXX", "00112233445566", "AMEND_SSI", approved_by
    )


def test_build_batch_file_with_approved_instructions() -> None:
    content = build_batch_file([_instruction("analyst.a")])
    lines = content.splitlines()
    assert lines[0] == "trade_id,counterparty_id,custodian_bic,account_number,action"
    assert lines[1].startswith("TRD-1001,CP-001")


def test_unapproved_writes_are_blocked() -> None:
    with pytest.raises(UnapprovedWriteError):
        build_batch_file([_instruction(None)])
