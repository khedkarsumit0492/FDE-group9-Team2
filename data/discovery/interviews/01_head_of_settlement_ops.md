# Raw interview notes: Head of Settlement Operations

> **SYNTHETIC DATA.** Invented for the FDE Day 2 role-play (Lab 3) with fictional Northbridge
> Securities stakeholders. Nobody here is real, and none of it is client data.
> These are the note-taker's raw, timestamped notes as typed during the interview. The cleaned-up
> version is in `01-discovery/README.md` (Interview 1).

| Field | Value |
|---|---|
| Interview ID | INT-01 |
| Interviewee | Priya Raman (fictional), Head of Settlement Operations |
| Role in project | Sponsor. Stance going in: champion, wants "full automation" |
| Lead interviewer | Client Lead |
| Observer | Architect |
| Note-taker | Trust and Eval |
| Date / length | Day 2, 15 min |

Tags: **S** = said by the stakeholder, **M** = measured by us, **A** = assumed by us, **?** = unknown / follow-up.

---

## Raw notes

**[00:00] OPEN**
- Purpose given: how breaks are handled today + what success looks like. No solution mentioned.
- PR: wants the playback sent to her **chief of staff**. → add to PEOPLE
- PR, unprompted: "I want this fully automated by next quarter." (S)

**[01:30] WALK THE CASE: last break she escalated**
- Last week: large **ETF sell** to a **European custodian** failed. (S)
- Cause: counterparty changed its custodian account. "Our SSI was three weeks stale." (S)
- Timeline: spotted late on T+1 → analyst chased by email → cpty replied **after cut-off** → trade failed. (S)
- Consequence: penalty + a call from the client's relationship manager. (S)
- Note-taker: stale SSI is the root cause again → ask ops lead how SSIs get updated.

**[04:00] QUANTIFY**
- Trades settled/day: ~**40,000** (S, ops dashboard)
- Breaks/day: ~**1,200** (S, ops dashboard)
- Mean handling time: ~**22 min** (S, "from the ticket timestamps"; **not checked**)
  - Note-taker: effort or elapsed? She didn't say. → **?**
- Escalated to senior / compliance: ~**35%** (S, ticket tags)
- Open after T+2: ~**6%** (S, ageing report)
- Settlement fails last quarter: "a few hundred" (S; exact figure → finance)
- Analysts: **22** across two shifts (S, headcount report)
- Loaded analyst cost: "around **₹12 a minute**" (S; HR finance to confirm)
  - Note-taker: the Day 2 deck assumes ₹20/min → conflict to resolve before the ROI model.

**[07:00] CONSTRAINTS**
- Shorter settlement cycle coming: "halves the time we have to fix anything." (S)
- Budget: "There is money for a pilot if the numbers stand up." No cap yet; she wants a **cost model** first. (S)
- Platform: "Whatever architecture approves. I don't want a science project." (S)

**[09:00] SUCCESS AND CLOSE / UNPACK "FULL AUTOMATION"**
- Success words: fewer fails · lower cost per break · nothing that creates new risk
- FDE: *What would full automation look like on a normal Tuesday?*
  PR: "Analysts would not touch routine breaks."
- FDE: *Which breaks count as routine?*
  PR: "The ones that follow the SOP, I think. Ask Daniel." → **?** (ops lead)
- FDE: *Worst thing that happens if one is handled wrongly?*
  PR: "A wrong instruction goes out and we fail a big trade. That's the one I lose sleep over."
- (pause) PR: would accept analysts approving the work "if it actually cuts handling time and fails.
  I care about the result, not the purity." (S)
- Note-taker: **this softens "full automation"** → human approval is acceptable to the sponsor.

**[13:00] PLAYBACK** (Lead read three sentences; see README)
- PR confirmed: "and show me the fail number, not just minutes."

**[15:00] END**

---

## Note-taker's after-call tidy-up

| Bucket | Item | Tag | Owner / how to check |
|---|---|---|---|
| FACT | ~40,000 trades settled/day | S | Ops dashboard |
| FACT | ~1,200 breaks/day | S | Ops dashboard |
| FACT | ~22 min mean handling time | S | Ticket timestamps (not checked) |
| FACT | ~35% escalated | S | Ticket tags |
| FACT | ~6% open after T+2 | S | Ageing report |
| FACT | 22 analysts, two shifts | S | Headcount report |
| FACT | Loaded analyst cost ~₹12/min | S | HR finance (deck assumes ₹20) |
| ASSUMED | Most breaks follow an SOP | A | Ticket sample |
| ASSUMED | 22 min is effort, not elapsed time | A | Baseline check |
| UNKNOWN | What "routine" means and its share | ? | Ops lead (Daniel) |
| UNKNOWN | Fail count and penalty cost last quarter | ? | Finance |
| UNKNOWN | Pilot budget cap | ? | Sponsor, after the cost model |

**People to add:** chief of staff (receives playback) · finance contact for penalty data (name TBC).
