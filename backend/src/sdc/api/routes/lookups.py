from fastapi import APIRouter, HTTPException

from sdc.api.deps import RepoDep
from sdc.domain.models import StandingSettlementInstruction, Trade
from sdc.mcp_servers.ssi_lookup import get_ssi
from sdc.mcp_servers.trade_lookup import get_trade

router = APIRouter()


@router.get("/trades/{trade_id}")
def trade(trade_id: str, repo: RepoDep) -> Trade:
    result = get_trade(repo, trade_id)
    if result is None:
        raise HTTPException(status_code=404, detail=f"Trade {trade_id} not found")
    return result


@router.get("/ssi/{counterparty_id}")
def ssi(counterparty_id: str, repo: RepoDep) -> StandingSettlementInstruction:
    """Always masked over HTTP - the full account number never leaves the backend."""
    result = get_ssi(repo, counterparty_id)
    if result is None:
        raise HTTPException(status_code=404, detail=f"SSI for {counterparty_id} not found")
    return result
