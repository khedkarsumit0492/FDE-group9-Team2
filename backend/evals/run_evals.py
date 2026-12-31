"""Offline eval runner (grows into increments 2.5, 4.1 and 4.2).

Usage (from backend/):
    uv run python evals/run_evals.py [--engine rules|bedrock] [--min-accuracy 0.8]
Exits non-zero below the threshold, so CI can use it as an eval gate (increment 4.6).
"""

import argparse
import json
import sys
from pathlib import Path

from sdc.config import get_settings
from sdc.repository import DataRepository
from sdc.triage import get_triager

GOLDEN_SET = Path(__file__).with_name("golden_set.jsonl")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--engine", default="rules")
    parser.add_argument("--min-accuracy", type=float, default=0.8)
    args = parser.parse_args()

    settings = get_settings()
    repo = DataRepository(settings.data_dir)
    kwargs = (
        {"model_id": settings.bedrock_model_id, "region": settings.aws_region}
        if args.engine == "bedrock"
        else {}
    )
    triager = get_triager(args.engine, **kwargs)

    cases = [json.loads(line) for line in GOLDEN_SET.read_text().splitlines() if line.strip()]
    correct = 0
    for case in cases:
        trade_break = repo.get_break(case["break_id"])
        if trade_break is None:
            print(f"{case['case_id']}: SKIP (break {case['break_id']} not in data)")
            continue
        got = triager.triage(trade_break).break_type
        ok = got == case["expected_break_type"]
        correct += ok
        print(
            f"{case['case_id']}: {'PASS' if ok else 'FAIL'} "
            f"expected={case['expected_break_type']} got={got}"
        )

    accuracy = correct / len(cases) if cases else 0.0
    print(f"\nbreak-type accuracy: {accuracy:.0%} ({correct}/{len(cases)}), engine={args.engine}")
    return 0 if accuracy >= args.min_accuracy else 1


if __name__ == "__main__":
    sys.exit(main())
