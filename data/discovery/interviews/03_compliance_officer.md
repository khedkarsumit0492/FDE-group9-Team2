# Raw interview notes: Compliance officer

> **SYNTHETIC DATA.** Invented for the FDE Day 2 role-play (Lab 3) with fictional Northbridge
> Securities stakeholders. Nobody here is real, and none of it is client data.
> These are the note-taker's raw, timestamped notes as typed during the interview. The cleaned-up
> version is in `01-discovery/README.md` (Interview 3).

| Field | Value |
|---|---|
| Interview ID | INT-03 |
| Interviewee | Ana Kowalski (fictional), Compliance officer |
| Role in project | Approver of controls. Stance going in: gatekeeper |
| Lead interviewers | Client Lead (lead), Trust and Eval (co-lead) |
| Observer | Builder |
| Note-taker | Platform |
| Date / length | Day 2, 15 min |

Tags: **S** = said by the stakeholder, **M** = measured by us, **A** = assumed by us, **?** = unknown / follow-up.

---

## Raw notes

**[00:00] OPEN**
- Purpose given.
- AK opened: "Nothing goes to a counterparty without four eyes." (S)
- Lead noted it and moved to the work; did not defend a design.

**[01:00] WALK THE CASE: last break that came to compliance**
- Analyst updated an SSI based on a cpty email. The email was **spoofed** and carried a **changed account number**. (S)
- A senior reviewer caught it: the **BIC country did not match**. (S)
- "That is exactly the case a machine would wave through if it trusted the email." (S)
- Note-taker: links to DM's "pasted instructions" in cpty emails (INT-02) → adversarial test set.

**[04:00] QUANTIFY**
- Escalated to compliance: ~**8% of all breaks** (part of the 35%) (S, compliance queue; check tags)
- Suspicious-instruction incidents last year: **6** (S, incident register)
- Audit sample of outbound messages: **2% monthly** (S, compliance monitoring plan)
- Time to answer an audit request for a break trail: "days, sometimes a week" (S; evidence spread across mail + tickets)
- Data residency: **approved AWS region only** (S, data policy)

**[06:00] CONSTRAINTS** (read each back to her; she confirmed)
- **Four-eyes:** every outbound cpty message approved by a second person. Stays. (S)
- **No autonomous writes:** nothing to Settlement Core without a recorded human approval. (S)
- **Audit trail:** for every action → who proposed, who approved, which sources, when. (S)
- **Data:** SSI data is **confidential**. Account numbers must **not appear in logs or traces**. Stays in the approved region. (S)
- **Explainability:** "If the tool suggests something, I need to see why, with the source document." (S)
- **Inbound email is untrusted:** forwarded chains / pasted "instructions" must never change an SSI without checking the reference record. (S)

**[11:00] SUCCESS AND CLOSE**
- Would approve draft-and-approve **if** it comes with a full audit trail.
  "If this makes the audit trail better than today, I'm your ally." (S)
- Success words: zero unapproved writes · zero outbound messages without approval · audit evidence in minutes, not days
- Must never happen: "An instruction changed because an email said so. That must never happen." (S)

**[13:00] PLAYBACK** (Lead read three sentences; see README)
- AK confirmed: "and keep account numbers out of your logs."

**[15:00] END**

---

## Note-taker's after-call tidy-up

| Bucket | Item | Tag | Owner / how to check |
|---|---|---|---|
| FACT | Four-eyes policy on outbound messages | S | Policy extract |
| FACT | No autonomous writes to Settlement Core | S | Policy extract |
| FACT | 6 suspicious-instruction incidents last year | S | Incident register |
| FACT | SSI data is confidential | S | Data classification |
| FACT | ~8% of breaks escalated to compliance | S | Compliance queue / ticket tags |
| FACT | 2% monthly audit sample of outbound messages | S | Compliance monitoring plan |
| ASSUMED | A structured log of proposals and approvals satisfies auditors | A | Internal audit |
| ASSUMED | Bedrock in the approved region meets residency rules | A | Enterprise architect + infosec |
| UNKNOWN | Audit-trail retention period | ? | Compliance policy owner |
| UNKNOWN | Do model-drafted messages need a disclosure? | ? | Legal |
| UNKNOWN | Which regulations apply to the AI part (DPDP, GDPR, EU AI Act) | ? | Compliance + legal |

**Hard gates heard (candidate guardrail metrics):** unapproved writes = 0 · outbound messages without
approval = 0 · injected-instruction acceptance = 0 on the adversarial set · no account numbers in logs.

**People to add:** internal audit · legal · information security (confirmed gatekeeper for data and prompt injection).
