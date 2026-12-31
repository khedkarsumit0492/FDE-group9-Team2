"""Bedrock Converse triager - increment 2.1 (TODO).

Acceptance criteria to hit:
  * valid JSON matching ``TriageResult`` on 20/20 sample breaks, with retry on invalid output
  * tokens and cost logged per call

Requires ``uv sync --extra aws`` and AWS credentials (SageMaker Studio execution role works).
"""

import json
import logging

from sdc.domain.models import TradeBreak, TriageResult

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = (
    "You triage post-trade settlement breaks. Respond with JSON only, matching this schema: "
    + json.dumps(TriageResult.model_json_schema())
)


class BedrockTriager:
    engine = "bedrock"

    def __init__(self, model_id: str, region: str, max_retries: int = 2) -> None:
        import boto3

        self.model_id = model_id
        self.max_retries = max_retries
        self.client = boto3.client("bedrock-runtime", region_name=region)

    def triage(self, trade_break: TradeBreak) -> TriageResult:
        last_error: Exception | None = None
        for attempt in range(self.max_retries + 1):
            response = self.client.converse(
                modelId=self.model_id,
                system=[{"text": SYSTEM_PROMPT}],
                messages=[{"role": "user", "content": [{"text": trade_break.model_dump_json()}]}],
                inferenceConfig={"temperature": 0},
            )
            usage = response.get("usage", {})
            logger.info("triage call attempt=%s usage=%s", attempt, usage)  # TODO: cost per call
            text = response["output"]["message"]["content"][0]["text"]
            try:
                return TriageResult.model_validate({**json.loads(text), "engine": self.engine})
            except ValueError as exc:
                last_error = exc
        raise RuntimeError("Model did not return valid triage JSON") from last_error
