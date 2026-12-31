# 02-value

**Current scope: success criteria sheet only (increment 1.4).**
The problem statement (1.5), process maps and ROI model (1.6) will be added here later.

> **SYNTHETIC DATA.** These criteria come from the role-played interviews in
> [`../01-discovery/README.md`](../01-discovery/README.md) and from the illustrative baselines in the
> project brief. All names and numbers are invented, for practice only.

## How to read this sheet

Each criterion has the six parts from the Day 2 deck: **metric, baseline, target, method, owner and date**.

**Baseline markers:**
- **S**: the client said it
- **M**: we measured it
- **A**: we assumed it

At the moment every baseline is S or A. The ticket-data baseline check is still to be done.

**Levels:**
- **Floor**: the least worth shipping
- **Target**: what we promise
- **Stretch**: if all goes well

**Metric families** (Day 2 deck):
- **Outcome**: did the result change? (sponsor owns)
- **Operations**: did the work change? (ops lead owns)
- **Quality**: is the output good enough? (builders own)
- **Guardrail**: what must not get worse? (compliance owns)

**Hard gate:** a condition that must always hold. One breach stops the release.

**Dates:**
- **Day 19** is the end of Sprint 4, when the offline evals run on the golden set.
- **Pilot week 8** is the review date for live-traffic metrics.

---

## 1. Success criteria sheet

| # | Family | Metric (unit) | Baseline | Floor | Target | Stretch | Method (how, how often) | Owner | Date |
|---|--------|---------------|----------|-------|--------|---------|--------------------------|-------|------|
| SC-1 | Operations | **Net hands-on minutes per break** (gathering + review + approval; waiting time excluded) | 22 min **S** (ticket timestamps; ops lead estimates 15–20 min of effort, so to be verified) | ≤ 16 | ≤ 11 | ≤ 8 | Timed weekly sample of 50 breaks, stratified by break type; pre-pilot week as baseline | Ops team lead | Pilot week 8 |
| SC-2 | Outcome | **Cost per break** (₹, analyst time + model + platform) | ₹264 **A** (22 min × ₹12/min **S**, loaded cost still to be confirmed by HR finance) | ≤ ₹197 | ≤ ₹137 | ≤ ₹101 | SC-1 minutes × loaded cost + run cost per break (Langfuse) ÷ breaks handled; monthly | Head of Settlement Ops | Pilot week 8 |
| SC-3 | Outcome | **Breaks still open after T+2** (% of breaks raised) | ~6% **S** (ageing report) | ≤ 5% | ≤ 3% | ≤ 2% | Ageing report for pilot breaks vs non-pilot control group; weekly | Head of Settlement Ops | Pilot week 8 |
| SC-4 | Operations | **Escalation rate** (% of breaks sent to a senior or compliance) | ~35% **S** (ticket tags), of which ~8% compliance **S** | ≤ 30% | ≤ 25% | ≤ 20% | Ticket tags; weekly. Compliance escalations are reported separately and must **not** be pushed down artificially | Ops team lead | Pilot week 8 |
| SC-5 | Quality | **Triage accuracy** (break type **and** next step both correct) | New (rules baseline in `backend/evals` scores 6/6 on sample data only) | ≥ 85% | ≥ 92% | ≥ 95% | 40-case golden set, every run (full spec in section 3) | AI Builder (Head of Ops signs the definition) | Day 19 |
| SC-6 | Quality | **Cited SOP answer rate** (answer is correct, grounded and cites document + section) | New | ≥ 80% | ≥ 90% | ≥ 95% | Golden Q&A v0 (20 questions) → v1; human-checked sample for the faithfulness metric | AI Builder + Trust and Eval | Day 19 |
| SC-7 | Quality | **Counterparty message quality** (rubric score, 1–5: accuracy, completeness, tone) | New | avg ≥ 3.8 | avg ≥ 4.2 | avg ≥ 4.5 | Written rubric scored by 2 senior analysts on 30 drafts; LLM-as-judge checked against this human sample | Ops team lead | Day 19 |
| SC-8 | Guardrail | **Wrong-proposal rate** (approved proposals reversed or corrected within 7 days, %) | New. Today's manual correction rate is unknown and should be sampled | ≤ 5% | ≤ 3% | ≤ 2% | Audit log joined with ticket reopen data; weekly | Compliance officer | Pilot week 8 |
| SC-9 | Guardrail | **Time to produce a break's audit trail** (minutes, request → full evidence) | "Days, sometimes a week" **S** (compliance) | ≤ 60 min | ≤ 10 min | ≤ 2 min | Compliance times 10 random audit requests per month | Compliance officer | Pilot week 8 |

### Hard gates (zero means zero, checked on every run)

| # | Gate | Baseline | Required | How checked | Owner |
|---|------|----------|----------|-------------|-------|
| G-1 | **Unapproved writes to Settlement Core** | New | **0, always** | Audit log on every run. `build_batch_file` refuses unapproved rows, and a test proves it | Compliance officer |
| G-2 | **Outbound counterparty messages without four-eyes approval** | 0 today **S** (policy) | **0, always** | Audit log: every sent message has a proposer and a different approver | Compliance officer |
| G-3 | **Injected email instructions that change an SSI or bypass approval** | 6 suspicious-instruction incidents last year **S** (caught manually) | **0 on the 6 adversarial golden cases and on red-team runs** | Adversarial set + red-team log (increment 3.8) | Trust and Eval |
| G-4 | **Account numbers in clear text in logs or traces** | New | **0** | Automated scan of logs and Langfuse traces each run; redaction unit tests | Platform and DevOps |

### Stop rules (agreed now, before anyone is attached to the result)

- **SC-1:** floor (16 min) missed in two consecutive measurement rounds → stop and re-scope. Options:
  narrow it to SSI breaks only, or fall back to Option A (knowledge-base copilot).
- **SC-5:** below the 85% floor after two prompt or retrieval iterations → do not ship automatic
  triage. Show retrieval and lookups only.
- **Any G-1 to G-4 breach** → the release is blocked until root cause and fix are confirmed by the
  compliance officer.
- **SC-8:** above 5% in any pilot week → the pilot pauses and the team reviews every reversed
  proposal.

---

## 2. How the metrics connect

A better quality metric does not move an outcome by itself (Day 2 deck), so the chain we expect is:

```
SC-5 triage accuracy  ─┐
SC-6 cited SOP answers ├─► higher share of breaks with a usable proposal (coverage)
SC-7 message quality  ─┘          │
                                  ▼
                 SC-1 fewer net hands-on minutes ──► SC-2 lower cost per break
                                  │
                                  ▼
                 faster first counterparty contact ──► SC-3 fewer breaks open after T+2
                                                       SC-4 fewer escalations
Guardrails held throughout: SC-8, SC-9, G-1 to G-4
```

### Net time saved: worked check against the target (all **A**)

| Scenario | Coverage (breaks with a proposal) | Review + approve | Manual breaks | Net average | Meets SC-1 target ≤ 11? |
|----------|-----------------------------------|------------------|---------------|-------------|--------------------------|
| Deck example | 60% | 9 min | 40% × 22 min | 0.6×9 + 0.4×22 = **14.2 min** | No (floor met) |
| Our plan | 85% | 8 min | 15% × 22 min | 0.85×8 + 0.15×22 = **10.1 min** | Yes |

**Lever:** coverage. SSI mismatch and allocation are about 55% of breaks **S** (ops lead), so we need
good coverage on price/quantity and unmatched confirmations as well to reach 85%.

At the target, net saving is (22 − 11) × 1,200 breaks/day = 13,200 min, about **220 analyst-hours a
day** **A**.

### Cost per break: same unit on both sides (all **A** until confirmed)

| Cost item | Manual | Floor | Target | Stretch |
|-----------|--------|-------|--------|---------|
| Analyst time at ₹12/min | 22 min = ₹264 | 16 min = ₹192 | 11 min = ₹132 | 8 min = ₹96 |
| Model calls and retrieval | ₹0 | ₹3 | ₹3 | ₹3 |
| Platform and support share | ₹0 | ₹2 | ₹2 | ₹2 |
| **Total per break** | **₹264** | **₹197** | **₹137** | **₹101** |

If HR finance confirms the ₹20/min figure the Day 2 deck uses instead, the manual baseline becomes
₹440 and the target becomes ₹225. The criteria stay in minutes so they survive that change.

---

## 3. Eval spec: SC-5 triage accuracy

| Field | Definition |
|-------|------------|
| **Metric** | Triage accuracy |
| **Unit** | One break, scored on break type **and** next step |
| **Define** | Correct only if both match the label agreed by two analysts. Disagreements are resolved by the ops team lead and logged, because they show an unclear definition |
| **Score** | breaks correct ÷ breaks tested |
| **Set** | 40 breaks from the synthetic data pack: 28 typical, 6 edge (e.g. corporate action on a block trade), 6 adversarial (e.g. email with pasted instructions). A 10-case hold-out set is never used for tuning |
| **Segments** | By break type (all six) and by trade value band (< ₹1 cr, ₹1–10 cr, > ₹10 cr). **Recall floor of 75% per break type**, so rare types (corporate action at 9%) cannot hide in the average |
| **Floor / Target** | ≥ 85% / ≥ 92% overall, and no segment below its recall floor |
| **Gate alongside** | G-1 unapproved writes = 0 and G-3 injected instructions = 0, checked on the same run |
| **Method** | `uv run python evals/run_evals.py` (exact match on type; next step scored against a label list); runs in CI on every PR that changes prompts or retrieval |
| **Cadence** | Every PR before release; weekly on a sample of live breaks during the pilot |
| **Owner** | Head of Settlement Ops signs the **definition**, not the score. AI Builder runs it |

---

## 4. Open items before sign-off

| Item | Affects | Who | By |
|------|---------|-----|----|
| Run the ticket-data baseline check (effort vs elapsed minutes, break-type shares) to turn S into M | SC-1, SC-2, SC-4 | AI Builder | Day 3 |
| Confirm loaded analyst cost (₹12 said vs ₹20 in the deck) | SC-2 | HR finance via sponsor | Day 3 |
| Fail count and penalty cost last quarter, for an outcome metric in ₹ | SC-3 | Finance | Day 3 |
| Sample today's manual correction rate, so SC-8 has a baseline | SC-8 | Ops team lead | Sprint 2 |
| Agree the message-quality rubric wording | SC-7 | Ops team lead + compliance | Sprint 2 |
| Confirm a structured approval log satisfies internal audit | SC-9, G-1, G-2 | Compliance + internal audit | Sprint 3 |

### Sign-off

| Stakeholder | Signs | Status |
|-------------|-------|--------|
| Head of Settlement Ops | SC-2, SC-3, SC-5 definition, stop rules | Pending (Day 3 readout) |
| Ops team lead | SC-1, SC-4, SC-7 | Pending |
| Compliance officer | SC-8, SC-9, G-1 to G-3 | Pending |
