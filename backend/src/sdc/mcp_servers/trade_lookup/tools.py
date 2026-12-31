from sdc.domain.models import Trade
from sdc.repository import DataRepository


def get_trade(repo: DataRepository, trade_id: str) -> Trade | None:
    """Look up a booked trade by its trade ID (e.g. ``TRD-1001``). Read-only."""
    return repo.get_trade(trade_id)
