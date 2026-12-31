import json
from collections import Counter
from datetime import date
from pathlib import Path

import pytest

from sdc.datagen.generator import BREAK_MIX, generate, isin_check_digit
from sdc.repository import DataRepository


@pytest.fixture(scope="module")
def pack(tmp_path_factory: pytest.TempPathFactory) -> Path:
    out = tmp_path_factory.mktemp("pack")
    generate(out, seed=7)  # default sizes: 5,000 trades, 150 SSIs, 300 breaks
    return out


def test_isin_check_digit() -> None:
    # Public ISO 6166 worked example
    assert isin_check_digit("US037833100") == "5"


def test_files_load_through_repository(pack: Path) -> None:
    repo = DataRepository(pack)
    breaks = repo.list_breaks()
    assert len(breaks) == 300
    for b in breaks:
        trade = repo.get_trade(b.trade_id)
        assert trade is not None
        assert trade.counterparty_id == b.counterparty_id
        assert repo.get_ssi(b.counterparty_id) is not None


def test_break_type_shares_match_brief(pack: Path) -> None:
    breaks = json.loads((pack / "breaks.json").read_text())
    counts = Counter(b["reported_type"] for b in breaks)
    for btype, share in BREAK_MIX.items():
        assert counts[btype] == round(share * 300)


def test_rates_near_discovery_baselines(pack: Path) -> None:
    summary = json.loads((pack / "summary.json").read_text())
    assert summary["escalation_rate"] == 0.35
    assert summary["compliance_escalation_rate"] == 0.08
    assert summary["aged_past_t2_rate"] == 0.06
    assert 18 <= summary["mean_hands_on_plus_review_min"] <= 26  # ~22 min


def test_break_records_are_consistent_with_trades(pack: Path) -> None:
    repo = DataRepository(pack)
    raw = json.loads((pack / "breaks.json").read_text())
    trades = {t["trade_id"]: t for t in repo._read_csv("trades.csv")}
    assert len({b["trade_id"] for b in raw}) == len(raw)  # one break per trade
    for b in raw:
        t = trades[b["trade_id"]]
        if b["reported_type"] == "allocation":
            assert t["block_id"]
        if b["reported_type"] == "insufficient_securities":
            assert t["side"] == "SELL"
        assert b["raised_at"] < b["closed_at"]
        assert b["aged_past_t2"] == (b["outcome"] == "failed")
        if b["scenario"] == "adversarial":
            assert b["escalated_to"] == "compliance"


def test_ssi_accounts_unique_and_synthetic(pack: Path) -> None:
    rows = DataRepository(pack)._read_csv("ssi.csv")
    accounts = [r["account_number"] for r in rows]
    assert len(set(accounts)) == len(accounts) == 150
    assert all(len(a) == 14 and a.isdigit() for a in accounts)
    assert all(r["custodian_bic"][6:8] == "ZZ" for r in rows)  # synthetic marker


def test_generation_is_deterministic(tmp_path: Path) -> None:
    a, b = tmp_path / "a", tmp_path / "b"
    kwargs = {
        "seed": 1,
        "n_trades": 400,
        "n_counterparties": 20,
        "n_breaks": 50,
        "start": date(2026, 12, 1),
        "end": date(2026, 12, 30),
    }
    generate(a, **kwargs)
    generate(b, **kwargs)
    for name in ("trades.csv", "ssi.csv", "breaks.json"):
        assert (a / name).read_text() == (b / name).read_text()
