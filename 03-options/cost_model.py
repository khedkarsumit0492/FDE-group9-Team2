"""Token cost model for Options A, B and C (increment 1.7).

SYNTHETIC / ILLUSTRATIVE. Every input below is an assumption (A) unless marked S (said in
discovery) or M (measured from data/synthetic). Prices are list prices to be re-checked in the AWS
Pricing Calculator for the approved region before the numbers are shown to the client.

Scope: model tokens only (input, cache write, cache read, output, reasoning, embeddings).
Excluded: vector store (OpenSearch Serverless / S3 Vectors), Bedrock Flows node transitions,
Guardrails text units, Lambda, logging, people.

Run:  python3 03-options/cost_model.py            (prints the README tables)
Edit the ASSUMPTIONS block and re-run to test a sensitivity.
"""

from __future__ import annotations

from dataclasses import dataclass

# --------------------------------------------------------------------------------------------
# ASSUMPTIONS
# --------------------------------------------------------------------------------------------

USD_INR = 88.0  # A: exchange rate
BREAKS_PER_DAY = 1_200  # S: ops dashboard (sponsor)
WORKING_DAYS = 250  # A: Day 3 deck ROI example
PILOT_SLICE = (
    0.43  # M: SSI mismatch + unmatched confirmation share, data/synthetic/summary.json
)
PILOT_DAYS = 63  # A: one quarter of working days
BUDGET_INR_PER_BREAK = (
    3.0  # A: "model calls and retrieval" line in 02-value cost per break
)

# USD per 1M tokens. A: Bedrock on-demand list prices, Claude 4.5 family. Reasoning (extended
# thinking) tokens are billed as output tokens. Cache write = 1.25x input, cache read = 0.1x input.
PRICES = {
    "haiku-4.5": {"in": 1.00, "out": 5.00, "cw": 1.25, "cr": 0.10, "min_cache": 4_096},
    "sonnet-4.5": {
        "in": 3.00,
        "out": 15.00,
        "cw": 3.75,
        "cr": 0.30,
        "min_cache": 1_024,
    },
    "titan-embed-v2": {"in": 0.02, "out": 0.0, "cw": 0.0, "cr": 0.0, "min_cache": 0},
}

# Share of cached-prefix calls that have to write the cache (A). At ~1,200 breaks over an
# 8-hour shift the 5-minute cache stays warm; writes happen after idle gaps and at shift start.
CACHE_WRITE_SHARE = 0.03

# Payload sizes in tokens. M where measured from data/synthetic (chars / 3.5 for JSON).
TOK = {
    "break": 230,  # M: break record JSON, mean 811 chars
    "trade": 120,  # M: trade row as JSON (16 fields), ~150 chars of values plus keys
    "ssi": 90,  # M: SSI row as JSON, account number masked
    "email": 1_200,  # A: free-form counterparty email with forwarded chain (not in the pack yet)
    "sop_chunk": 300,  # A: KB chunk size (fixed-size chunking, 300 tokens)
}
EMAIL_SHARE = 0.60  # A: breaks that arrive with an email or confirmation text to read


@dataclass
class Step:
    name: str
    model: str
    runs_on: float  # share of breaks (or calls per break, if > 1) that run this step
    uncached_in: int
    cached_in: int = 0  # static prefix tokens eligible for prompt caching
    out: int = 0
    reasoning: int = 0
    note: str = ""

    def cache_applies(self) -> bool:
        return self.cached_in >= PRICES[self.model]["min_cache"] and self.cached_in > 0

    def usd_per_run(self) -> float:
        p = PRICES[self.model]
        if self.cache_applies():
            cached = (
                self.cached_in * CACHE_WRITE_SHARE * p["cw"]
                + self.cached_in * (1 - CACHE_WRITE_SHARE) * p["cr"]
            )
            uncached = self.uncached_in * p["in"]
        else:  # prefix too short to cache (or no cache): billed as normal input
            cached = 0.0
            uncached = (self.uncached_in + self.cached_in) * p["in"]
        return (uncached + cached + (self.out + self.reasoning) * p["out"]) / 1e6

    def usd_per_break(self) -> float:
        return self.usd_per_run() * self.runs_on


# --------------------------------------------------------------------------------------------
# OPTION A: Bedrock Knowledge Base copilot (RetrieveAndGenerate), assistive, no actions
# --------------------------------------------------------------------------------------------
def build_a(tok: dict, model: str = "haiku-4.5") -> list[Step]:
    q = (
        0.8 * 1.5
    )  # A: used on 80% of breaks, 1.5 questions each -> 1.2 queries per break
    return [
        Step(
            "Embed the question",
            "titan-embed-v2",
            q,
            40,
            note="Query vector for the KB search",
        ),
        Step(
            "Generate cited answer",
            model,
            q,
            uncached_in=500
            + 60
            + 300
            + 5 * tok["sop_chunk"],  # template + question + pasted context + 5 chunks
            out=350,
            note="KB-managed prompt: no cache point, no reasoning",
        ),
    ]


# --------------------------------------------------------------------------------------------
# OPTION B: Bedrock Flows, deterministic workflow with LLM prompt nodes
# --------------------------------------------------------------------------------------------
def build_b(
    tok: dict, email_share: float = EMAIL_SHARE, draft_model: str = "sonnet-4.5"
) -> list[Step]:
    return [
        Step(
            "Classify break (prompt node)",
            "haiku-4.5",
            1.0 * 1.03,  # 3% JSON retries (A)
            uncached_in=tok["break"],
            cached_in=1_500,
            out=60,
            note="Taxonomy + 6 few-shot examples; below Haiku's 4,096 cache minimum",
        ),
        Step(
            "Extract fields from email/confirmation",
            "haiku-4.5",
            email_share,
            uncached_in=tok["email"],
            cached_in=700,
            out=200,
            note="JSON fields; prefix too short to cache",
        ),
        Step(
            "Lookups: trade + SSI (Lambda nodes)",
            "haiku-4.5",
            0.0,
            0,
            note="Deterministic, no tokens",
        ),
        Step(
            "Retrieve SOP (KB node, query embedding)",
            "titan-embed-v2",
            0.79,
            40,
            note="Retrieve only; generation happens in the draft node",
        ),
        Step(
            "Draft message + explanation (prompt node)",
            draft_model,
            0.70,
            uncached_in=tok["break"]
            + tok["trade"]
            + tok["ssi"]
            + 200
            + 4 * tok["sop_chunk"],
            cached_in=2_200,
            out=400,
            note="Style guide, four-eyes rules, templates cached; runs where a message is needed",
        ),
    ]


# --------------------------------------------------------------------------------------------
# OPTION C: Bedrock Agent (action groups + KB + return of control for approval)
# --------------------------------------------------------------------------------------------
# Each orchestration call re-sends the static prompt (instructions, action-group schemas, KB
# description) plus the growing scratchpad. Reasoning is on for orchestration steps.
C_STATIC = 3_200  # A: agent orchestration template + 3 action groups + KB description
C_OVERRUN = 1.20  # A: +20% extra steps on messy breaks (re-plans, retries)


def build_c(
    tok: dict,
    email_share: float = EMAIL_SHARE,
    model: str = "sonnet-4.5",
    reasoning_scale: float = 1.0,
    overrun: float = C_OVERRUN,
) -> list[Step]:
    c_input = tok["break"] + round(
        email_share * tok["email"]
    )  # break + average email text
    scratch = 0
    steps: list[Step] = []

    def orch(name: str, observation: int, out: int, reasoning: int, note: str) -> None:
        nonlocal scratch
        scratch += observation
        steps.append(
            Step(
                name,
                model,
                overrun,
                uncached_in=c_input + scratch,
                cached_in=C_STATIC,
                out=out,
                reasoning=round(reasoning * reasoning_scale),
                note=note,
            )
        )
        scratch += out

    orch(
        "1 Plan + classify -> call get_trade",
        0,
        150,
        400,
        "First pass over break and email",
    )
    orch(
        "2 Read trade -> call get_ssi",
        tok["trade"],
        80,
        200,
        "Observation: trade record",
    )
    orch("3 Read SSI -> search KB", tok["ssi"], 80, 200, "Observation: masked SSI")
    steps.append(
        Step(
            "4 KB response generation",
            model,
            overrun,
            uncached_in=600 + 50 + 5 * tok["sop_chunk"],
            out=300,
            note="Agent's built-in KB answer step; not cached",
        )
    )
    steps.append(
        Step("4a Embed KB query", "titan-embed-v2", overrun, 40, note="Query vector")
    )
    orch(
        "5 Propose resolution + draft -> return control",
        300,
        500,
        600,
        "Human approval via return of control",
    )
    orch(
        "6 After approval: log + finish",
        50,
        120,
        100,
        "Approval result in, final answer out",
    )
    return steps


OPTION_A, OPTION_B, OPTION_C = build_a(TOK), build_b(TOK), build_c(TOK)


# --------------------------------------------------------------------------------------------
# REPORT
# --------------------------------------------------------------------------------------------


def inr(usd: float) -> float:
    return usd * USD_INR


def table(steps: list[Step]) -> str:
    rows = [
        "| Step | Model | Runs per break | Input (uncached) | Cached prefix | Output | Reasoning | ₹ per run | ₹ per break |",
        "|------|-------|---------------:|-----------------:|--------------:|-------:|----------:|----------:|------------:|",
    ]
    for s in steps:
        if s.runs_on == 0:
            rows.append(
                f"| {s.name} | none | {s.runs_on:.2f} | 0 | 0 | 0 | 0 | 0 | 0 |"
            )
            continue
        cached = f"{s.cached_in:,}" + (
            "" if s.cache_applies() or not s.cached_in else " (not cached)"
        )
        rows.append(
            f"| {s.name} | {s.model} | {s.runs_on:.2f} | {s.uncached_in:,} | {cached} | {s.out:,} | "
            f"{s.reasoning:,} | {inr(s.usd_per_run()):.3f} | {inr(s.usd_per_break()):.3f} |"
        )
    tot = sum(s.usd_per_break() for s in steps)
    rows.append(f"| **Total** | | | | | | | | **{inr(tot):.2f}** |")
    return "\n".join(rows)


def tokens_per_break(steps: list[Step]) -> dict[str, float]:
    t = {"in": 0.0, "cache_read": 0.0, "cache_write": 0.0, "out": 0.0, "reasoning": 0.0}
    for s in steps:
        if s.cache_applies():
            t["cache_read"] += s.cached_in * (1 - CACHE_WRITE_SHARE) * s.runs_on
            t["cache_write"] += s.cached_in * CACHE_WRITE_SHARE * s.runs_on
            t["in"] += s.uncached_in * s.runs_on
        else:
            t["in"] += (s.uncached_in + s.cached_in) * s.runs_on
        t["out"] += s.out * s.runs_on
        t["reasoning"] += s.reasoning * s.runs_on
    return t


def summary() -> str:
    rows = [
        "| Option | Tokens in (uncached) | Cache read | Cache write | Output | Reasoning | ₹ per break | vs ₹3 budget | ₹ per day | ₹ lakh per year | Pilot quarter (slice) ₹ |",
        "|--------|-----:|-----:|-----:|-----:|-----:|-----:|-----|-----:|-----:|-----:|",
    ]
    for name, steps in [
        ("A. KB copilot", OPTION_A),
        ("B. Bedrock Flows", OPTION_B),
        ("C. Bedrock Agent", OPTION_C),
    ]:
        t = tokens_per_break(steps)
        per = inr(sum(s.usd_per_break() for s in steps))
        day = per * BREAKS_PER_DAY
        ok = (
            "within"
            if per <= BUDGET_INR_PER_BREAK
            else f"{per / BUDGET_INR_PER_BREAK:.1f}x over"
        )
        rows.append(
            f"| {name} | {t['in']:,.0f} | {t['cache_read']:,.0f} | {t['cache_write']:,.0f} | {t['out']:,.0f} | "
            f"{t['reasoning']:,.0f} | {per:.2f} | {ok} | {day:,.0f} | {day * WORKING_DAYS / 1e5:.1f} | "
            f"{day * PILOT_SLICE * PILOT_DAYS:,.0f} |"
        )
    return "\n".join(rows)


def per_break(steps: list[Step], uplift: float = 1.0) -> float:
    return inr(sum(s.usd_per_break() for s in steps)) * uplift


def no_cache(steps: list[Step]) -> list[Step]:
    """Same steps with every cached prefix billed as plain input."""
    from dataclasses import replace

    return [
        replace(s, uncached_in=s.uncached_in + s.cached_in, cached_in=0) for s in steps
    ]


def sensitivity() -> str:
    long_email = {**TOK, "email": 2_500}
    rows = [
        ("Base case", build_a(TOK), build_b(TOK), build_c(TOK), 1.0),
        (
            "No prompt caching",
            build_a(TOK),
            no_cache(build_b(TOK)),
            no_cache(build_c(TOK)),
            1.0,
        ),
        (
            "Long email chains (2,500 tokens)",
            build_a(long_email),
            build_b(long_email),
            build_c(long_email),
            1.0,
        ),
        (
            "Every break has an email",
            build_a(TOK),
            build_b(TOK, email_share=1.0),
            build_c(TOK, email_share=1.0),
            1.0,
        ),
        (
            "C reasoning doubled, 50% overrun",
            build_a(TOK),
            build_b(TOK),
            build_c(TOK, reasoning_scale=2, overrun=1.5),
            1.0,
        ),
        (
            "C on Haiku 4.5 (no cache: prefix < 4,096)",
            build_a(TOK),
            build_b(TOK),
            build_c(TOK, model="haiku-4.5"),
            1.0,
        ),
        (
            "B draft on Haiku 4.5",
            build_a(TOK),
            build_b(TOK, draft_model="haiku-4.5"),
            build_c(TOK),
            1.0,
        ),
        (
            "+10% in-region endpoint premium",
            build_a(TOK),
            build_b(TOK),
            build_c(TOK),
            1.10,
        ),
        ("FX at ₹95 per USD", build_a(TOK), build_b(TOK), build_c(TOK), 95 / USD_INR),
    ]
    out = [
        "| Scenario | A ₹/break | B ₹/break | C ₹/break | C within ₹3? |",
        "|----------|----------:|----------:|----------:|--------------|",
    ]
    for name, a, b, c, up in rows:
        cc = per_break(c, up)
        out.append(
            f"| {name} | {per_break(a, up):.2f} | {per_break(b, up):.2f} | {cc:.2f} | "
            f"{'yes' if cc <= BUDGET_INR_PER_BREAK else 'no'} |"
        )
    return "\n".join(out)


if __name__ == "__main__":
    for name, steps in [("A", OPTION_A), ("B", OPTION_B), ("C", OPTION_C)]:
        print(f"\n### Option {name}\n")
        print(table(steps))
    print("\n### Summary\n")
    print(summary())
    print("\n### Sensitivity\n")
    print(sensitivity())
