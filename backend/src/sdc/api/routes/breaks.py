from fastapi import APIRouter, HTTPException

from sdc.api.deps import RepoDep, TriagerDep
from sdc.domain.models import TradeBreak, TriageResult

router = APIRouter()


@router.get("")
def list_breaks(repo: RepoDep) -> list[TradeBreak]:
    return repo.list_breaks()


@router.get("/{break_id}")
def get_break(break_id: str, repo: RepoDep) -> TradeBreak:
    trade_break = repo.get_break(break_id)
    if trade_break is None:
        raise HTTPException(status_code=404, detail=f"Break {break_id} not found")
    return trade_break


@router.post("/{break_id}/triage")
def triage_break(break_id: str, repo: RepoDep, triager: TriagerDep) -> TriageResult:
    return triager.triage(get_break(break_id, repo))
