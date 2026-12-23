---
name: position-revision-incentive
description: "Score and record position revisions, not victories — debate systems produce knowledge only when changing one's mind under evidence is the rewarded move. Use when: debate system design, agent argumentation, multi-agent disagreement, sycophancy, debate scoring."
---

# Position-Revision Incentive

> Score and record position revisions, not victories — debate systems produce knowledge only when changing one's mind under evidence is the rewarded move.

- **Type**: `debate`
- **Toolization**: `t3`
- **Execution Tier**: `reasoning_llm`
- **Confidence**: `0.85`
- **Provenance**: crucible debate system, 148 sessions, formalized 2026-08-15 (original card #262)

## When to Use (Triggers)

- debate system design
- agent argumentation
- multi-agent disagreement
- sycophancy
- debate scoring

## Steps

1. Record every position revision in the archive with the same weight as original contributions
2. Grade revision QUALITY: structural revisions ('I was wrong because assumption X fails, because...') score A; social concessions ('you have a point too') score nothing
3. Count revisions into standings — make high-quality revision a visible badge, not a stain
4. Ensure information escalation: revisions must follow NEW information injection (opponent stances, rebuttal targets, weak-point directives) — else revisions are social

## Blind Spots & Handoff

- Measures epistemic quality of revisions, not factual correctness of the final consensus
- Breaks down under strong power asymmetry or forced compliance between agents/users
- **Handoff to**: `strawman-detection`, `decision-three-questions`

## Handoff Contract

- **Requires**: prior stance and new evidence/rebuttal turn; revision statement
- **Produces**: revision quality grade (structural/conditional/social); logged assumption delta

## Failure Conditions

- Revision inflation: rewarding revisions too easily breeds performative reversals — keep quality bar strict (structural/conditional/split revisions only)
- Power asymmetry: forced 'revision' by the weaker party is surrender, not progress — veto must be independent of revision scoring
- Revision != correctness: grading measures information content of the revision process; conclusions still need independent verification

---

## Reference Notes

# Position-Revision Incentive

## When
Debate systems, review systems, any multi-agent orchestration where agents CAN change their minds.

## Core logic
Default debate incentive points at "winning" → strawmen, trench-digging, fence-sitting. Point it at **revision**:

> Position revision = cognitive progress, not losing.

Real vs fake revisions:

| Fake | Real |
|------|------|
| "you have a point too" | "I was wrong because assumption X fails, structurally because..." |
| repositioning (same stance, new words) | split revision (keep the right part, drop the wrong part, redraw the boundary) |
| social concession | conditional revision ("if evidence X appears, I should switch to Y") |
| "everyone's right" | disagreement refinement ("we actually disagree about Y, not X") |

## Key insights
1. **Revision is the ONLY signal a debate produced knowledge** — zero-revision debates were ships passing. Read the revision table first when auditing an archive.
2. **Revision is information, not virtue**: grade the new information it produces (what failed, why, boundary redraw).
3. **Agent application**: add to debate prompts — "your revisions are recorded and scored; holding position scores nothing." Zero-sum → knowledge-production game.

## Case
148-session debate archive: headline stats read "8/8 revisions all A-grade" (a session where every participant revised under evidence) — the badge people compete for.

## Risks
- Performative revision inflation (strict quality gate).
- Power asymmetry → forced revisions (independent veto channel).
