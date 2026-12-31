"""Break triage: classify a break and suggest the next step (increment 2.1)."""

from sdc.triage.base import Triager
from sdc.triage.rules import RuleBasedTriager

__all__ = ["RuleBasedTriager", "Triager", "get_triager"]


def get_triager(engine: str, **kwargs: str) -> Triager:
    if engine == "rules":
        return RuleBasedTriager()
    if engine == "bedrock":
        from sdc.triage.bedrock import BedrockTriager  # optional dependency (boto3)

        return BedrockTriager(**kwargs)
    raise ValueError(f"Unknown triage engine: {engine!r}")
