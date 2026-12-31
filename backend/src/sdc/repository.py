"""Read-only access to the (mock) trade capture, SSI and break data.

Today this reads the synthetic files under ``data/``. Later the same interface can be backed by the
mock REST services from the data pack; callers (API, MCP servers, agent) should not care.
"""

import csv
import json
from functools import cached_property
from pathlib import Path

from sdc.domain.models import StandingSettlementInstruction, Trade, TradeBreak


class DataRepository:
    def __init__(self, data_dir: Path) -> None:
        self.data_dir = data_dir

    @cached_property
    def _breaks(self) -> dict[str, TradeBreak]:
        raw = json.loads((self.data_dir / "breaks.json").read_text(encoding="utf-8"))
        return {b["break_id"]: TradeBreak.model_validate(b) for b in raw}

    @cached_property
    def _trades(self) -> dict[str, Trade]:
        return {r["trade_id"]: Trade.model_validate(r) for r in self._read_csv("trades.csv")}

    @cached_property
    def _ssis(self) -> dict[str, StandingSettlementInstruction]:
        return {
            r["counterparty_id"]: StandingSettlementInstruction.model_validate(r)
            for r in self._read_csv("ssi.csv")
        }

    def _read_csv(self, name: str) -> list[dict[str, str]]:
        with (self.data_dir / name).open(newline="", encoding="utf-8") as f:
            return list(csv.DictReader(f))

    def list_breaks(self) -> list[TradeBreak]:
        return list(self._breaks.values())

    def get_break(self, break_id: str) -> TradeBreak | None:
        return self._breaks.get(break_id)

    def get_trade(self, trade_id: str) -> Trade | None:
        return self._trades.get(trade_id)

    def get_ssi(self, counterparty_id: str) -> StandingSettlementInstruction | None:
        return self._ssis.get(counterparty_id)
