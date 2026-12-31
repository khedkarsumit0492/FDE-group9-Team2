# Raw interview notes: Ops team lead

> **SYNTHETIC DATA.** Invented for the FDE Day 2 role-play (Lab 3) with fictional Northbridge
> Securities stakeholders. Nobody here is real, and none of it is client data.
> These are the note-taker's raw, timestamped notes as typed during the interview. The cleaned-up
> version is in `01-discovery/README.md` (Interview 2).

| Field | Value |
|---|---|
| Interview ID | INT-02 |
| Interviewee | Daniel Mehta (fictional), Ops team lead |
| Role in project | Runs the desk day to day. Stance going in: cautious about adoption |
| Lead interviewers | Client Lead (lead), AI Builder (co-lead) |
| Observer | Platform |
| Note-taker | Architect |
| Date / length | Day 2, 15 min |

Tags: **S** = said by the stakeholder, **M** = measured by us, **A** = assumed by us, **?** = unknown / follow-up.

---

## Raw notes

**[00:00] OPEN**
- Purpose given.
- DM early: "Is this about cutting my team?" → Lead: aim is to understand the work.
- Guarded for the first few minutes; opened up once we asked for a real case.

**[01:30] WALK THE CASE: "Walk me through the last break you chased, step by step"**
1. Break lands in the exception queue with the morning batch, ~**07:30**. (S)
2. Opens the booked trade in **trade capture**, then the cpty record in the **SSI database** (separate login). (S)
3. Searches the **ops wiki** for the SOP. "There are two SSI SOPs and they disagree on when to call versus email." (S)
4. Checks the **shared mailbox** for earlier threads with that cpty. (S)
5. Writes the email; a **senior checks it** before it goes out. (S)
6. Waits. Reply at **15:10**, with a forwarded chain from the custodian. (S)
7. Updates the instruction → into the **Settlement Core batch file** before the **18:00 IST** cut-off. (S)
- Hands-on ≈ **18 min**; elapsed ≈ **7.5 h**. "Most of the day is waiting, not working." (S)
- Note-taker: compare with sponsor's 22 min → maybe 22 min is elapsed for some, effort for others. → **A**

**[05:00] QUANTIFY**
- SSI mismatch + missing allocation: "more than half, maybe **55%**" (S, his sense → check tickets)
- Hands-on, SSI break: **15–20 min** (S, estimate)
- Hands-on, corporate-action break: **45+ min**; "Reading the notice is the slow part." (S)
- Systems touched per break: **4–5** (S, from walkthrough)
- Cpty emails sent/day: ~**400** (**A**, derived from the shared-mailbox volume he quoted)
- SOP ambiguous: "one in five" breaks (S, not measured)
- New analyst productive after ~**3 months** (S)

**[09:00] CONSTRAINTS**
- "My analysts know what they are doing. If a tool sends something wrong under their name, I lose them." (S)
- Message quality: cpties judge the desk on its emails; tone + accuracy both count. (S)
- Cpty emails are messy: free-form, forwarded text from other parties, sometimes **pasted instructions**. (S)
  - Note-taker: prompt-injection risk → flag for compliance + infosec.
- Allocations: "pure rules. We just don't have the rules in one place." (S)
- Insufficient securities = funding / borrow decision. "No tool decides that." (S)
- "Infosec will never agree to this." (S)
  - Lead: *Who in infosec, and what would they need to see?* → he will introduce us. Don't reassure; log it.

**[12:00] SUCCESS AND CLOSE**
- "Give me the right SOP section and the two records side by side, and draft the email. Let me decide." (S)
- Adoption risk: if analysts must re-check everything, they'll **ignore the tool within two weeks**. (S)
- Supports it as an assistant; still worried it's a headcount play.

**[13:30] PLAYBACK** (Lead read three sentences; see README)
- DM confirmed: "and it must not make my people look careless to counterparties."

**[15:00] END**

---

## Note-taker's after-call tidy-up

| Bucket | Item | Tag | Owner / how to check |
|---|---|---|---|
| FACT | Morning batch lands ~07:30 | S | Exception queue logs |
| FACT | Settlement Core cut-off 18:00 IST | S | Settlement Core owner |
| FACT | A senior reviews outbound emails | S | Compliance (INT-03) |
| FACT | Two SSI SOPs contradict each other (he named both pages) | S | Ops wiki |
| FACT | Last break: ~18 min hands-on, ~7.5 h elapsed | S | Ticket timestamps |
| ASSUMED | ~55% of breaks are SSI or allocation | A | Ticket break-type shares |
| ASSUMED | ~400 outbound emails/day | A | Mailbox stats |
| ASSUMED | 22 min is elapsed time, not effort | A | Compare with 15–20 min; baseline check |
| UNKNOWN | Who owns the SOPs and keeps them current | ? | Ops wiki owner |
| UNKNOWN | Do ticket timestamps capture waiting time? | ? | Ticket system admin |
| UNKNOWN | How often cpty emails conflict with our SSI | ? | Mailbox sample |

**Systems mentioned:** exception queue · trade capture · SSI database (separate login) · ops wiki ·
shared mailbox · Settlement Core (batch file, 18:00 IST cut-off).

**People to add:** ops wiki owner · senior analysts (the four-eyes in practice) · information security (intro via DM).
