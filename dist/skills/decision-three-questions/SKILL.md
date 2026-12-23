---
name: decision-three-questions
description: "Match review depth to decision irreversibility: simple=Q1, medium=Q1+Q2, major=Q1+Q2+Q3 — baseline data, worst-3 outcomes, who objects. Use when: technical choice, architecture decision, go no-go, risk review, before committing, decision review."
---

# Progressive Decision Three-Questions

> Match review depth to decision irreversibility: simple=Q1, medium=Q1+Q2, major=Q1+Q2+Q3 — baseline data, worst-3 outcomes, who objects.

- **Type**: `decision`
- **Toolization**: `t1`
- **Execution Tier**: `reasoning_llm`
- **Confidence**: `0.9`
- **Provenance**: crucible system lead role SOAL, formalized 2026-08-15 (original card #260)

## When to Use (Triggers)

- technical choice
- architecture decision
- go no-go
- risk review
- before committing
- decision review

## Steps

1. Grade the decision on 3 axes (time cost / reversibility / blast radius) — take the most conservative axis
2. Q1 baseline: name >=1 verifiable number/file/source; no baseline -> run minimal measurement FIRST; all estimates carry uncertainty (+-30% floor)
3. Q2 worst-3: three SPECIFIC failure scenarios with trigger conditions (not 'could go wrong' hand-waving)
4. Q3 opposition: >=1 concrete objector (person/role/future-self stance) + their reasoning; 'nobody objects' = either trivial or blind

## Blind Spots & Handoff

- Cannot supply missing empirical baselines without running measurements or reading primary sources
- Deterministic lint gates only detect missing keywords; semantic rigor still requires an LLM judge or human reviewer
- **Handoff to**: `strawman-detection`, `blind-spot-field`

## Handoff Contract

- **Requires**: proposed decision statement; time/reversibility/blast-radius context
- **Produces**: graded review depth (Q1/Q1+Q2/Q1+Q2+Q3); baseline references, worst-3 triggers, concrete objector reasoning

## Failure Conditions

- Using Q1 to indefinitely defer deciding (data-request as avoidance) — Q1 output must have a time-box
- Applying all three questions to trivial reversible decisions (process bureaucracy)
- Reversing order: risk-listing without baseline data is imagination, constraints-free

## Deterministic Lint Rules

- no-baseline: decision doc lacking verifiable data reference
- missing-opposition: major-flagged decision lacking Q2/Q3

---

## Reference Notes

# Progressive Decision Three-Questions

## When
Any decision — file edit to architecture bet. Humans and agents alike.

## Core logic
Review depth must match irreversibility:

| Grade | Criteria (most conservative axis wins) | Required |
|-------|----------------------------------------|----------|
| Simple (<30min, reversible) | low risk single op | Q1 |
| Medium (30min-2h, partial) | bugfix, feature, external interaction | Q1+Q2 |
| Major (>2h / irreversible / P0) | tech choice, architecture, public release | Q1+Q2+Q3 |

- **Q1 baseline**: ≥1 verifiable number/file/source. "Feels right" fails. All estimates carry ±30%.
- **Q2 worst-3**: specific scenarios + trigger conditions. Can't name 3 = either haven't thought, or genuinely low-risk — distinguish which.
- **Q3 opposition**: ≥1 concrete objector + reasoning. No objector = blind spot until you role-play one.

## Key insights
1. **Order is not swappable**: without Q1, Q2 risk-listing follows your desired conclusion.
2. **Q3 is a meta-check on Q1/Q2**: objector perspectives expose biased data sources and missed risk surfaces — Q3 output often rewrites Q1/Q2.
3. Ships as **decision gates**: `no-baseline` and `missing-opposition` lint rules.

## Case
Open-sourcing decision (2026-08-15): live-checked ecosystem data first (2 awesome lists, all-capability plugins, preview-stage API), three worst outcomes (API churn / zero-demand / focus dilution), three named objectors → output: staged plan with timebox instead of all-in.

## Risks
- Q1 as deferral tactic (bind a deadline).
- Don't bureaucratize trivial decisions.
