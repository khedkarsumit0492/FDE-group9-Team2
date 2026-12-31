from sdc.mcp_servers.ssi_lookup import get_ssi
from sdc.mcp_servers.trade_lookup import get_trade
from sdc.repository import DataRepository


def test_get_trade(repo: DataRepository) -> None:
    trade = get_trade(repo, "TRD-1001")
    assert trade is not None
    assert trade.counterparty_id == "CP-001"
    assert get_trade(repo, "missing") is None


def test_get_ssi_masks_by_default(repo: DataRepository) -> None:
    masked = get_ssi(repo, "CP-001")
    full = get_ssi(repo, "CP-001", reveal_account=True)
    assert masked is not None
    assert full is not None
    assert masked.account_number == "**********5566"
    assert full.account_number == "00112233445566"
