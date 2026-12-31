from sdc.domain.models import StandingSettlementInstruction
from sdc.guardrails.redaction import mask_account_number
from sdc.repository import DataRepository


def get_ssi(
    repo: DataRepository, counterparty_id: str, *, reveal_account: bool = False
) -> StandingSettlementInstruction | None:
    """Look up the standing settlement instruction for a counterparty (e.g. ``CP-001``). Read-only.

    The account number is masked unless the caller explicitly needs the full value.
    """
    ssi = repo.get_ssi(counterparty_id)
    if ssi is None or reveal_account:
        return ssi
    return ssi.model_copy(update={"account_number": mask_account_number(ssi.account_number)})
