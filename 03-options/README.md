# 03-options

Token/cost model, options trade-off matrix A/B/C (1.7-1.8)

**Current scope: token cost model (increment 1.7).** The options trade-off matrix (1.8) will be
added here later and will use the ₹ per break figures below for its "cost" column.

> **SYNTHETIC / ILLUSTRATIVE.** Volumes come from the role-played interviews in
> [`../01-discovery/README.md`](../01-discovery/README.md). Payload sizes are measured from
> [`../data/synthetic/`](../data/synthetic/). The budget line comes from
> [`../02-value/README.md`](../02-value/README.md). Model prices are list prices **assumed** for
> this exercise. Re-check every price in the AWS Pricing Calculator for the approved region before
> anything goes to the client.

**Markers:** **S** = said by the client, **M** = measured from the synthetic pack, **A** = assumed by us.

**Reproduce or change any number:** `python3 03-options/cost_model.py`. It uses the standard library
only. Edit the `ASSUMPTIONS` block, re-run, and paste the tables back here.

---

## 1. The three options and the AWS service for each

| Option | Brief's description | Service we cost | What drives tokens |
|--------|---------------------|-----------------|--------------------|
| **A. Knowledge-base copilot** | Q&A for analysts; assistive, takes no actions | **Bedrock Knowledge Base**, `RetrieveAndGenerate` | Retrieved SOP chunks sent to the model on every question |
| **B. Deterministic workflow** | LLM steps for classification and drafting | **Bedrock Flows** (prompt nodes, KB node, Lambda nodes) | One model call per LLM node; lookups and rules use no tokens |
| **C. Agent with approval gate** | Agent uses tools; a human approves actions | **Bedrock Agent** (action groups for trade/SSI lookup, KB attached, return of control for approval) | The orchestration prompt is re-sent on every reasoning step, with a scratchpad that grows each time |

> The brief names *LangGraph on AgentCore* for Option C. The team chose **Bedrock Agents** for the
> Sprint 1 costing. Token behaviour is similar: both re-send context on every step. AgentCore
> Runtime charges are not tokens and are outside this model.

## 2. Scope of this model

| In (token costs) | Out (costed later, in 1.8 or the Pricing Calculator) |
|------------------|------------------------------------------------------|
| Input tokens, uncached | Vector store (OpenSearch Serverless or S3 Vectors) |
| Prompt-cache writes and reads | Bedrock Flows node-transition charges |
| Output tokens | Bedrock Guardrails text units |
| Reasoning (extended thinking) tokens, billed as output | Lambda, Step Functions, API Gateway, logging, Langfuse |
| Embedding tokens (KB queries and ingestion) | Build effort, people, support |

---

## 3. Assumptions

### 3.1 Volumes

| Input | Value | Mark | Source |
|-------|-------|------|--------|
| Breaks per day | 1,200 | S | Ops dashboard (sponsor) |
| Working days per year | 250 | A | Day 3 deck ROI example |
| Pilot slice: SSI mismatch + unmatched confirmation | 43% of breaks | M | `data/synthetic/summary.json` (`pilot_slice_share`) |
| Pilot length | 63 working days (one quarter) | A | Sponsor: "money for a pilot" |
| Breaks arriving with an email or confirmation text | 60% | A | Ops lead: emails are free-form and frequent; ~400 a day **A** |
| Model + retrieval budget per break | ₹3 | A | `02-value`, cost per break table |
| Exchange rate | ₹88 per USD | A | To confirm with finance |

### 3.2 Model prices (USD per 1 million tokens)

| Model | Used for | Input | Cache write | Cache read | Output (and reasoning) | Minimum cacheable prefix |
|-------|----------|------:|------------:|-----------:|-----------------------:|-------------------------:|
| Claude Haiku 4.5 | A answers, B classify and extract | 1.00 | 1.25 | 0.10 | 5.00 | 4,096 tokens |
| Claude Sonnet 4.5 | B drafting, C orchestration | 3.00 | 3.75 | 0.30 | 15.00 | 1,024 tokens |
| Titan Text Embeddings V2 | KB query and ingestion vectors | 0.02 | n/a | n/a | n/a | n/a |

All prices are **A** (on-demand list prices, to be verified for the region). Haiku 4.5 is the model
already configured in `backend/src/sdc/config.py`.

### 3.3 Payload sizes (tokens)

| Payload | Tokens | Mark | How we got it |
|---------|-------:|------|---------------|
| Break record (JSON) | 230 | M | Mean 811 characters across 300 synthetic breaks, ÷ 3.5 characters per token |
| Trade record (JSON) | 120 | M | 16 fields, ~150 characters of values plus keys |
| SSI record (JSON, account number masked) | 90 | M | ~96 characters per row plus keys |
| Counterparty email with forwarded chain | 1,200 | A | Not in the synthetic pack yet. Ops lead: "free-form, forwarded text from other parties" |
| SOP chunk from the knowledge base | 300 | A | Fixed-size chunking at 300 tokens; 40 SOPs in the pack |

### 3.4 Caching and reasoning rules we applied

- **Prompt caching applies only to a static prefix** (instructions, schemas, style guide, few-shot
  examples) and only if that prefix is at least the model's minimum. Break data, emails, SOP chunks
  and tool results change on every call, so they are always billed as uncached input.
- **Cache warmth:** at about 1,200 breaks across an 8-hour shift (2–3 a minute), the 5-minute
  cache stays warm. We assume **3% of cached calls pay a cache write** (after idle gaps and at shift
  start) and 97% pay a cache read. **A**
- **Option A has no cache.** `RetrieveAndGenerate` manages the prompt itself, so we cannot place a
  cache point. It is cheap enough without one.
- **Option B: the classify and extract prefixes (1,500 and 700 tokens) are below Haiku 4.5's 4,096
  minimum, so they are not cached.** Only the Sonnet drafting node (2,200-token style guide and
  templates) is cached.
- **Reasoning tokens are used only in Option C.** The agent has to plan which tool to call next.
  Options A and B run at temperature 0 with no extended thinking: A answers a question, and B's
  path is fixed by the flow.
- **Retries:** 3% of Option B classify calls retry on invalid JSON (`max_retries=2` in
  `backend/src/sdc/triage/bedrock.py`). Option C gets a **20% step overrun** for re-plans and
  retries on messy breaks.

---

## 4. Option A: Bedrock Knowledge Base copilot

**Flow:** analyst asks a question in the ops console → KB embeds it → retrieves the top 5 SOP chunks →
Haiku 4.5 writes a cited answer. No tools, no writes, no drafts sent.

**Usage assumption:** used on 80% of breaks, 1.5 questions each → **1.2 queries per break**. **A**

**Prompt per query:** KB template 500 + question 60 + context the analyst pastes 300 + 5 chunks × 300 = 2,360 input tokens. Output: a 350-token cited answer.

| Step | Model | Runs per break | Input (uncached) | Cached prefix | Output | Reasoning | ₹ per run | ₹ per break |
|------|-------|---------------:|-----------------:|--------------:|-------:|----------:|----------:|------------:|
| Embed the question | titan-embed-v2 | 1.20 | 40 | 0 | 0 | 0 | 0.000 | 0.000 |
| Generate cited answer | haiku-4.5 | 1.20 | 2,360 | 0 | 350 | 0 | 0.362 | 0.434 |
| **Total** | | | | | | | | **0.43** |

**One-time KB ingestion:** 40 SOPs × ~3,000 tokens = 120,000 embedding tokens ≈ **₹0.21**. Weekly
re-syncs cost about the same. Embeddings round to zero in every option.

**Reading:** this is the cheapest option because only one model call runs per question, and it uses Haiku.
The cost risk is not tokens. The risk is that A only saves the "find the right SOP" minutes, so it
may not reach the SC-1 target of 11 net minutes.

---

## 5. Option B: Bedrock Flows deterministic workflow

**Flow (one flow run per break):**

```
Input node (break record)
  → Prompt node: classify break type          [Haiku 4.5, all breaks]
  → Condition: email/confirmation attached?
      → Prompt node: extract fields           [Haiku 4.5, 60% of breaks]
  → Lambda nodes: get_trade, get_ssi           [no tokens]
  → Condition: break type
      → allocation / insufficient securities: rule result + alert, no draft
      → others: KB node retrieves 4 SOP chunks [embedding only]
               → Prompt node: draft message + explanation [Sonnet 4.5, 70% of breaks]
  → Output node → ops console for four-eyes approval
```

| Step | Model | Runs per break | Input (uncached) | Cached prefix | Output | Reasoning | ₹ per run | ₹ per break |
|------|-------|---------------:|-----------------:|--------------:|-------:|----------:|----------:|------------:|
| Classify break (prompt node) | haiku-4.5 | 1.03 | 230 | 1,500 (not cached) | 60 | 0 | 0.179 | 0.184 |
| Extract fields from email/confirmation | haiku-4.5 | 0.60 | 1,200 | 700 (not cached) | 200 | 0 | 0.255 | 0.153 |
| Lookups: trade + SSI (Lambda nodes) | none | 0.00 | 0 | 0 | 0 | 0 | 0 | 0 |
| Retrieve SOP (KB node, query embedding) | titan-embed-v2 | 0.79 | 40 | 0 | 0 | 0 | 0.000 | 0.000 |
| Draft message + explanation (prompt node) | sonnet-4.5 | 0.70 | 1,840 | 2,200 | 400 | 0 | 1.092 | 0.764 |
| **Total** | | | | | | | | **1.10** |

**Why these runs-per-break figures:**
- **Draft on 70% of breaks:** the four break types that end in a counterparty message are SSI 28%,
  price/quantity 17%, unmatched confirmation 15%, and the half of allocation breaks that need
  one (10%). **M** shares from the pack; the allocation split is from the ops lead **S**.
- **SOP retrieval on 79% of breaks:** every type except insufficient securities (11%) and the
  rule-only half of allocation breaks.

**Reading:** about 70% of B's token cost is the Sonnet drafting node. That is deliberate, because message quality
(SC-7) is what the ops lead cares about most. Caching saves about 24% (₹1.45 → ₹1.10). The lookups and
rules cost nothing in tokens, which is why B stays close to A in cost while doing much more.

---

## 6. Option C: Bedrock Agent with approval gate

**Flow (one agent session per break):** the agent's ReAct loop calls the model once per step. Every
call re-sends the **static orchestration prompt** (agent instructions + 3 action-group schemas + KB
description ≈ 3,200 tokens, **A**). That prefix is cached on Sonnet, whose minimum is 1,024. Each call
also re-sends the **dynamic context**: the break, the average email text, and a **scratchpad that grows** with every
tool result and earlier output. These are uncached. Approval happens through *return of control*:
the session pauses for the analyst, then resumes.

| Step | Model | Runs per break | Input (uncached) | Cached prefix | Output | Reasoning | ₹ per run | ₹ per break |
|------|-------|---------------:|-----------------:|--------------:|-------:|----------:|----------:|------------:|
| 1 Plan + classify -> call get_trade | sonnet-4.5 | 1.20 | 950 | 3,200 | 150 | 400 | 1.090 | 1.309 |
| 2 Read trade -> call get_ssi | sonnet-4.5 | 1.20 | 1,220 | 3,200 | 80 | 200 | 0.805 | 0.966 |
| 3 Read SSI -> search KB | sonnet-4.5 | 1.20 | 1,390 | 3,200 | 80 | 200 | 0.850 | 1.020 |
| 4 KB response generation | sonnet-4.5 | 1.20 | 2,150 | 0 | 300 | 0 | 0.964 | 1.156 |
| 4a Embed KB query | titan-embed-v2 | 1.20 | 40 | 0 | 0 | 0 | 0.000 | 0.000 |
| 5 Propose resolution + draft -> return control | sonnet-4.5 | 1.20 | 1,770 | 3,200 | 500 | 600 | 2.033 | 2.439 |
| 6 After approval: log + finish | sonnet-4.5 | 1.20 | 2,320 | 3,200 | 120 | 100 | 1.017 | 1.220 |
| **Total** | | | | | | | | **8.11** |

**Why C costs about 7× B:**
1. **More calls:** six model calls per break against B's one to three, plus a 20% overrun.
2. **Re-sent context:** the email and break are sent five times rather than once. That makes
   uncached input ~11,800 tokens per break against ~4,200 in B.
3. **Reasoning tokens:** ~1,800 per break, billed at the output rate ($15 per million). They are about
   **30% of C's cost**.
4. **Sonnet on every step**, including the cheap "read the trade, call the next tool" steps.

Caching still matters: without it C would be ₹12.50 per break instead of ₹8.11.

---

## 7. Summary

| Option | Tokens in (uncached) | Cache read | Cache write | Output | Reasoning | ₹ per break | vs ₹3 budget | ₹ per day | ₹ lakh per year | Pilot quarter (slice) ₹ |
|--------|-----:|-----:|-----:|-----:|-----:|-----:|-----|-----:|-----:|-----:|
| A. KB copilot | 2,880 | 0 | 0 | 420 | 0 | 0.43 | within | 521 | 1.3 | 14,112 |
| B. Bedrock Flows | 4,242 | 1,494 | 46 | 462 | 0 | 1.10 | within | 1,322 | 3.3 | 35,807 |
| C. Bedrock Agent | 11,808 | 18,624 | 576 | 1,476 | 1,800 | 8.11 | 2.7x over | 9,733 | 24.3 | 263,666 |

Per day = ₹ per break × 1,200. Per year = × 250 days. Pilot quarter = per day × 43% slice × 63 days.

### Tokens in context: the analyst's time is still the big number

| | Manual today | Option A | Option B | Option C |
|---|---:|---:|---:|---:|
| Token cost per break | ₹0 | ₹0.43 | ₹1.10 | ₹8.11 |
| Analyst cost per break at the SC-1 target (11 min × ₹12) | ₹264 (22 min) | n/a, A alone is unlikely to reach 11 min | ₹132 | ₹132 |
| Token cost as a share of the ₹132 saved per break | — | — | **0.8%** | **6.1%** |

Even Option C's tokens are small next to analyst time. They still matter because C breaks the ₹3
line in `02-value` by 2.7×, and its cost grows fastest when breaks get messy (see below).

---

## 8. Sensitivity

| Scenario | A ₹/break | B ₹/break | C ₹/break | C within ₹3? |
|----------|----------:|----------:|----------:|--------------|
| Base case | 0.43 | 1.10 | 8.11 | no |
| No prompt caching | 0.43 | 1.45 | 12.50 | no |
| Long email chains (2,500 tokens) | 0.43 | 1.17 | 9.35 | no |
| Every break has an email | 0.43 | 1.20 | 8.87 | no |
| C reasoning doubled, 50% overrun | 0.43 | 1.10 | 13.11 | no |
| C on Haiku 4.5 (no cache: prefix < 4,096) | 0.43 | 1.10 | 4.17 | no |
| B draft on Haiku 4.5 | 0.43 | 0.71 | 8.11 | no |
| +10% in-region endpoint premium | 0.48 | 1.21 | 8.92 | no |
| FX at ₹95 per USD | 0.47 | 1.19 | 8.76 | no |

**What moves the answer:**
- **A and B hardly move.** Their prompts are short and each payload is sent only once.
- **C is sensitive to agent behaviour.** Extra steps and longer reasoning raise its cost (₹13 at 50% overrun).
  So do longer emails, because every step re-sends them. Its cost needs a **step budget and a reasoning budget** in
  the design, not just a model choice.
- **Moving C to Haiku halves its cost but still misses ₹3.** Its 3,200-token prefix is below Haiku's
  4,096 cache minimum, so the caching benefit is lost.

### A combined design that fits the budget (input for 1.8)

Run **B on every break** and hand only the non-routine breaks to **C**: corporate actions (9%),
ambiguous-SOP cases ("one in five", **S**) and adversarial or edge cases. Call that about 20% of
breaks, which B's classifier routes out:

> ₹1.10 + 20% × ₹8.11 = **₹2.72 per break**, within ₹3 (≈ ₹8.2 lakh a year)

This matches the facilitator's break-type view in the project brief: a workflow for SSI and
confirmations, and a RAG-heavy agent for corporate actions. It also matches the sponsor's test of
"when not to use an agent".

---

## 9. Open items

| Item | Affects | Who | By |
|------|---------|-----|----|
| Price both options in the AWS Pricing Calculator for the approved region (brief 1.7: "two AWS options costed") | All ₹ figures | Solution Architect | Day 4 |
| Confirm the in-region vs cross-region inference price for Claude 4.5 (data residency, compliance **S**) | All | Solution Architect + InfoSec | Day 4 |
| Measure real email lengths once the email set is in the pack (1,200 tokens is **A**) | B extract, every C step | AI Builder | Sprint 2 |
| Log actual tokens per call (`backend/src/sdc/triage/bedrock.py` TODO) and replace **A** with **M** | All | AI Builder | Sprint 2 |
| Measure the real Bedrock Agent orchestration prompt size and steps per break on 10 breaks | C | AI Builder | Sprint 2 |
| Check prompt-caching support in Bedrock Flows prompt nodes and Bedrock Agents for the chosen model | B, C | AI Builder | Sprint 2 |
| Confirm the FX rate and the ₹3 model budget | Budget check | Finance via sponsor | Day 4 |
| Add the non-token lines (vector store, Flows transitions, Guardrails, AgentCore) for the options matrix | 1.8 | Platform and DevOps | Day 5 |
