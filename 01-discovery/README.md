# 01-discovery

Stakeholder map, interview notes, system inventory, pain-point log (increments 1.1–1.3).

> **SYNTHETIC DATA.** These are invented notes from role-played interviews with fictional Northbridge
> Securities stakeholders, made for practice. Nobody here is real, and none of it is client data.

## Discovery interview notes (Day 2, Lab 3)

**Synthetic data files:** the note-taker's raw notes are in
[`data/discovery/interviews/`](../data/discovery/interviews/) (one file per stakeholder), and every
note item, tagged by bucket and S/M/A, is in
[`data/discovery/interview_notes.jsonl`](../data/discovery/interview_notes.jsonl).

**How these notes work** (Day 2 deck, "Taking notes live"):

- Every line goes in one of five buckets: **FACTS**, **ASSUMED**, **UNKNOWN** (with who can answer it),
  **QUOTES** (exact words, especially about success) and **PEOPLE**.
- Every number is marked **S** (said), **M** (measured) or **A** (assumed), with its source.
- Each interview follows the arc **Open → Walk the case → Quantify → Constraints → Success and close**.
- Each one ends with a three-sentence playback.

| # | Stakeholder | Stance going in | Lead interviewer | Note-taker | Time |
|---|-------------|-----------------|------------------|------------|------|
| 1 | Priya Raman, Head of Settlement Operations (sponsor) | Champion, wants "full automation" | Client Lead | Trust and Eval | 15 min |
| 2 | Daniel Mehta, Ops team lead | Cautious about adoption | Client Lead + AI Builder | Architect | 15 min |
| 3 | Ana Kowalski, Compliance officer | Gatekeeper | Client Lead + Trust and Eval | Platform | 15 min |

_Names are fictional placeholders for the role-players._

---

### Interview 1: Head of Settlement Operations (sponsor)

**Date:** Day 2 · **Duration:** 15 min · **Interviewers:** Client Lead (lead), Architect (observer)

#### Open
- Purpose given: understand how breaks are handled today and what success would look like. We did
  not mention any solution.
- She asked for the playback to be sent to her chief of staff.

#### Walk the case: the last break she escalated
- Last week a large ETF sell to a European custodian failed because the counterparty had changed its
  custodian account. "Our SSI was three weeks stale."
- It was spotted late on T+1, the analyst chased by email, the counterparty replied after cut-off,
  and the trade failed. A penalty followed, plus a call from the client's relationship manager.

#### Quantify
| Item | Value | Mark | Source |
|------|-------|------|--------|
| Trades settled per day | ~40,000 | S | Ops dashboard |
| Breaks per day | ~1,200 | S | Ops dashboard |
| Mean handling time per break | ~22 min | S | "From the ticket timestamps" (not checked) |
| Escalated to senior / compliance | ~35% | S | Ticket tags |
| Breaks open after T+2 | ~6% | S | Ageing report |
| Settlement fails last quarter | "a few hundred" | S | Exact figure → finance |
| Analysts on the desk | 22 across two shifts | S | Headcount report |
| Loaded analyst cost | "around ₹12 a minute" | S | HR finance to confirm (Day 2 deck uses an assumed ₹20) |

#### Constraints
- The move to a shorter settlement cycle "halves the time we have to fix anything".
- Budget: "There is money for a pilot if the numbers stand up." No cap given yet; she wants a cost
  model first.
- Platform: "Whatever architecture approves. I don't want a science project."

#### Success and close
- Success to her means fewer fails, lower cost per break and nothing that creates new risk.
- Asked what full automation would look like on a normal Tuesday: "Analysts would not touch routine
  breaks." Asked which breaks count as routine: "The ones that follow the SOP, I think. Ask Daniel."
- Asked what is the worst thing that happens if one is handled wrongly: "A wrong instruction goes out
  and we fail a big trade. That's the one I lose sleep over."
- After a pause she said she would accept analysts approving the work "if it actually cuts handling
  time and fails. I care about the result, not the purity."

#### Notes by bucket
- **FACTS**
  - ~1,200 breaks/day (S, ops dashboard)
  - ~35% escalated (S, ticket tags)
  - ~6% open after T+2 (S, ageing report)
  - 22 analysts (S)
- **ASSUMED**
  - Most breaks follow an SOP (A → check tickets)
  - The 22-minute handling time is effort, not elapsed time including waiting (A → baseline check)
- **UNKNOWN**
  - What "routine" means and what share of breaks it covers → ops lead
  - Fail count and penalty cost last quarter → finance
  - Pilot budget cap → sponsor, after she has seen the cost model
- **QUOTES**
  - "I want this fully automated by next quarter."
  - "Analysts would not touch routine breaks."
  - "I care about the result, not the purity."
- **PEOPLE**
  - Chief of staff (receives the playback)
  - Finance contact for penalty data (name TBC)

#### Playback (three sentences)
> You want fewer settlement fails and a lower cost per break before the settlement cycle gets shorter,
> without adding operational risk. "Full automation" mostly means analysts no longer doing the
> SOP-driven lookups and chasing by hand, and you would accept analysts approving the work if it moves
> handling time and fails. We'll check the 22-minute and 35% figures against the ticket data and come
> back with a cost model before you set a pilot budget.

She confirmed it, and added: "and show me the fail number, not just minutes."

---

### Interview 2: Ops team lead

**Date:** Day 2 · **Duration:** 15 min · **Interviewers:** Client Lead (lead), AI Builder (co-lead), Platform (observer)

#### Open
- Purpose given. He asked early on: "Is this about cutting my team?" We said the aim was to
  understand the work. He stayed guarded for the first few minutes.

#### Walk the case: "Walk me through the last break you chased, step by step"
1. The break appears in the exception queue in the morning batch, around 07:30.
2. He opens the booked trade in trade capture, then the counterparty's record in the SSI database
   (a separate login).
3. He searches the ops wiki for the SOP. "There are two SSI SOPs and they disagree on when to call
   versus email."
4. He checks the shared mailbox for any earlier thread with that counterparty.
5. He writes the email to the counterparty, and a senior checks it before it goes out.
6. He waits. The reply came at 15:10 with a forwarded chain from the custodian.
7. He updates the instruction, and it goes into the Settlement Core batch file before the 18:00 IST
   cut-off.
- Hands-on time about 18 min, elapsed time about 7.5 hours. "Most of the day is waiting, not working."

#### Quantify
| Item | Value | Mark | Source |
|------|-------|------|--------|
| Share of breaks that are SSI mismatch or missing allocation | "more than half, maybe 55%" | S | His sense; check tickets |
| Hands-on time, SSI break | 15–20 min | S | His estimate |
| Hands-on time, corporate-action break | 45+ min | S | "Reading the notice is the slow part" |
| Systems touched per break | 4–5 | S | Walkthrough above |
| Emails sent to counterparties per day | ~400 | A | Derived from the shared-mailbox volume he quoted |
| Breaks where the SOP is ambiguous | "one in five" | S | Not measured |
| Time for a new analyst to become productive | ~3 months | S | His experience |

#### Constraints
- Analysts must stay in control: "My analysts know what they are doing. If a tool sends something
  wrong under their name, I lose them."
- Message quality matters: counterparties judge the desk on its emails. Tone and accuracy both count.
- Counterparty emails are messy. They are free-form, often carry forwarded text from other parties,
  and sometimes contain pasted instructions.
- Allocations are "pure rules. We just don't have the rules in one place."
- Insufficient-securities breaks are a funding or borrow decision. "No tool decides that."

#### Success and close
- Success to him: "Give me the right SOP section and the two records side by side, and draft the
  email. Let me decide."
- Adoption risk: if analysts have to re-check everything, they will ignore the tool within two weeks.
- He supports it as an assistant, but is worried it is a headcount play.

#### Notes by bucket
- **FACTS**
  - Morning batch lands around 07:30 (S)
  - Settlement Core cut-off is 18:00 IST (S)
  - A senior reviews outbound emails (S)
  - Two SSI SOPs contradict each other (S, he named both pages)
- **ASSUMED**
  - About 55% of breaks are SSI or allocation (A → ticket break-type shares)
  - ~400 outbound emails/day (A → mailbox stats)
  - The 22-minute figure is elapsed time, not effort (A → compare with his 15–20 min)
- **UNKNOWN**
  - Who owns the SOPs and how they are kept current → ops wiki owner
  - Whether ticket timestamps capture waiting time → ticket system admin
  - How often a counterparty email contains instructions that conflict with our SSI → sample the mailbox
- **QUOTES**
  - "My analysts know what they are doing."
  - "Most of the day is waiting, not working."
  - "Give me the right SOP section and the two records side by side, and draft the email. Let me decide."
- **PEOPLE**
  - Ops wiki owner (new: add to the stakeholder map)
  - Senior analysts who review emails (new: they are the four-eyes in practice)
  - Information security: he said "Infosec will never agree to this". We asked who and what they would
    need to see, and he will introduce us.

#### Playback (three sentences)
> Your analysts spend most of their hands-on time gathering records and finding the right SOP, and
> most of the elapsed time waiting on counterparties. What would help is the right SOP section, the
> trade and SSI side by side, and a draft email the analyst decides on. Allocation and
> insufficient-securities breaks are rules or human decisions, not things a tool should decide.

He confirmed it, and added: "and it must not make my people look careless to counterparties."

---

### Interview 3: Compliance officer

**Date:** Day 2 · **Duration:** 15 min · **Interviewers:** Client Lead (lead), Trust and Eval (co-lead), Builder (observer)

#### Open
- Purpose given. She opened with: "Nothing goes to a counterparty without four eyes." We noted it
  and asked about the work rather than defending a design.

#### Walk the case: the last break that came to compliance
- An analyst updated an SSI based on a counterparty email. The email had been spoofed and carried a
  changed account number. A senior reviewer caught it because the BIC country did not match.
- "That is exactly the case a machine would wave through if it trusted the email."

#### Quantify
| Item | Value | Mark | Source |
|------|-------|------|--------|
| Breaks escalated to compliance (part of the 35%) | ~8% of all breaks | S | Compliance queue; check tags |
| Suspicious-instruction incidents last year | 6 | S | Incident register |
| Audit sample of outbound messages | 2% monthly | S | Compliance monitoring plan |
| Time to answer an audit request for a break trail | "days, sometimes a week" | S | Evidence is spread across mail and tickets |
| Data residency | Approved AWS region only | S | Data policy |

#### Constraints
- **Four-eyes:** every outbound counterparty message is approved by a second person. That stays.
- **No autonomous writes:** nothing writes to Settlement Core without a human approval on record.
- **Audit trail:** for every action, who proposed it, who approved it, what sources were used, and when.
- **Data:** SSI data is classified confidential. Account numbers must not appear in logs or traces.
  Data stays in the approved region.
- **Explainability:** "If the tool suggests something, I need to see why, with the source document."
- **Inbound email is untrusted:** forwarded chains and pasted "instructions" must never change an SSI
  without verification against the reference record.

#### Success and close
- She would approve a draft-and-approve flow if it comes with a full audit trail. "If this makes the
  audit trail better than today, I'm your ally."
- Success to her: zero unapproved writes, zero outbound messages without approval, and audit
  evidence produced in minutes, not days.
- What must never happen: an instruction changed because an email said so.

#### Notes by bucket
- **FACTS**
  - Four-eyes policy on outbound messages (S, policy extract)
  - No autonomous writes to the core (S)
  - 6 suspicious-instruction incidents last year (S, incident register)
  - SSI data is confidential (S, data classification)
- **ASSUMED**
  - A structured log of proposals and approvals would satisfy auditors (A → confirm with internal audit)
  - Bedrock in the approved region meets residency rules (A → enterprise architect and infosec)
- **UNKNOWN**
  - Retention period for the audit trail → compliance policy owner
  - Whether model-drafted messages need a disclosure → legal
  - Which regulations apply to the AI component (DPDP, GDPR, EU AI Act exposure) → compliance + legal
- **QUOTES**
  - "Nothing goes to a counterparty without four eyes."
  - "If this makes the audit trail better than today, I'm your ally."
  - "An instruction changed because an email said so. That must never happen."
- **PEOPLE**
  - Internal audit (new)
  - Legal (new)
  - Information security (confirmed as the gatekeeper for data and prompt injection)

#### Playback (three sentences)
> Four-eyes on every outbound message and no write to Settlement Core without a recorded human
> approval are hard requirements, not preferences. You would support a draft-and-approve flow if every
> proposal shows its sources and leaves a complete, searchable audit trail. Inbound counterparty email
> is untrusted input and must never change an SSI without checking it against the reference record.

She confirmed it, and added: "and keep account numbers out of your logs."

---

## Synthesis (Day 2, Lab 4)

### Success words heard
| Stakeholder | Their words | Draft metric (for the criteria sheet, 1.4) |
|-------------|-------------|--------------------------------------------|
| Head of Ops | "fewer fails" | Breaks open after T+2: 6% → target TBD (Outcome) |
| Head of Ops | "lower cost per break" | Cost per break: ₹264 (22 min × ₹12, A) → target TBD (Outcome) |
| Head of Ops | "fully automated" | Not a criterion. Its real meaning is "analysts don't do routine lookups" |
| Ops lead | "side by side… let me decide" | Net minutes per break: 22 → 11 (Operations) |
| Ops lead | "don't make my people look careless" | Message quality rubric score (Quality) |
| Ops lead | "right SOP section" | Retrieval hit rate and cited answers (Quality) |
| Compliance | "four eyes", "never without approval" | Unapproved writes = 0, every run (hard gate) |
| Compliance | "audit trail better than today" | Time to produce a break's audit trail: days → minutes (Guardrail) |
| Compliance | "changed because an email said so" | Injected-instruction acceptance = 0 on the adversarial set (hard gate) |

### Conflicts to resolve
- "Full automation" (Head of Ops) versus four-eyes and no autonomous writes (Compliance). The sponsor
  has already shown she would accept approval if handling time and fails improve.
- Is 22 min effort or elapsed time? The ops lead's walkthrough suggests 15–20 min of effort inside
  about 7.5 h elapsed. The **baseline check on the ticket data** will settle it.
- Loaded cost: ₹12/min said by the sponsor versus ₹20/min assumed in the Day 2 deck. Confirm with HR
  finance before the ROI model (1.6).

### Break types: first tags from the interviews
| Break type | Tag | Evidence |
|------------|-----|----------|
| SSI mismatch | Workflow + LLM draft + human approval | Ops lead: lookup then email. Compliance: never trust the email |
| Missing/wrong allocation | **Rule (not an agent)** | Ops lead: "pure rules" |
| Price/quantity mismatch | Rule + LLM explanation | Comparison is deterministic |
| Unmatched confirmation | RPA / workflow chase | Repetitive follow-up |
| Corporate-action impact | RAG-heavy, possibly an agent | Ops lead: "reading the notice is the slow part" |
| Insufficient securities | **Deterministic alert + human decision (not an agent)** | Ops lead: "No tool decides that" |

### Open unknowns and who can answer
| Unknown | Owner | Needed by |
|---------|-------|-----------|
| Share of "routine" breaks | Ops lead + ticket data | Day 3 |
| Fail count and penalty cost last quarter | Finance | Day 3 (ROI model) |
| Real loaded analyst cost | HR finance | Day 3 |
| Whether ticket timestamps include waiting time | Ticket system admin | Day 3 |
| Audit-trail retention period | Compliance policy owner | Sprint 3 |
| Disclosure on model-drafted messages | Legal | Sprint 3 |
| Infosec requirements for SSI data and email input | Information security (intro via ops lead) | Sprint 1 |

### New stakeholders to add to the map (1.1)
- Ops wiki owner
- Senior analysts (the four-eyes reviewers)
- Internal audit
- Legal
- Finance
- Ticket system admin
