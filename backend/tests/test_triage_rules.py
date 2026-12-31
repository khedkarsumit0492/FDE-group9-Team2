import pytest

from sdc.domain.models import BreakType
from sdc.repository import DataRepository
from sdc.triage import RuleBasedTriager


def test_rule_triager_matches_labels_on_sample_breaks(repo: DataRepository) -> None:
    triager = RuleBasedTriager()
    for trade_break in repo.list_breaks():
        assert triager.triage(trade_break).break_type == trade_break.reported_type


@pytest.mark.parametrize("description", ["", "Something odd happened"])
def test_unknown_break_is_escalated(repo: DataRepository, description: str) -> None:
    trade_break = repo.list_breaks()[0].model_copy(update={"description": description})
    result = RuleBasedTriager().triage(trade_break)
    assert result.break_type == BreakType.UNKNOWN
    assert result.confidence == 0.0
    assert "Escalate" in result.next_step
