---
name: blind-spot-field
description: "Agent role definitions must declare blind spots (non-empty, specific, with mitigation) — blind spots are routing metadata, more informative than capability claims. Use when: agent persona design, multi-agent roles, role definition, sycophancy prevention, trust routing."
---

# Blind-Spot Self-Declaration Field

> Agent role definitions must declare blind spots (non-empty, specific, with mitigation) — blind spots are routing metadata, more informative than capability claims.

- **Type**: `design`
- **Toolization**: `t3`
- **Execution Tier**: `reasoning_llm`
- **Confidence**: `0.85`
- **Provenance**: crucible system IDENTITY design, 8 roles all compliant, formalized 2026-08-15 (original card #261)

## When to Use (Triggers)

- agent persona design
- multi-agent roles
- role definition
- sycophancy prevention
- trust routing

## Steps

1. For every role card, add blind_spots field: >=1 entry, cannot be empty (no blind spots = omniscient = dangerous)
2. Each entry: specific limitation + failure mode + mitigation (who/what calibrates it)
3. Use blind spots as trust-routing metadata: claims crossing a role's blind spot require cross-verification
4. Recalibrate: blind spots drift as capabilities change — review with each retrospective

## Blind Spots & Handoff

- Cannot verify whether a declared mitigation mechanism is actually executed in CI or runtime
- Not a substitute for automated permission boundaries or capability sandboxing
- **Handoff to**: `runtime-buildtime-separation`, `decision-three-questions`

## Handoff Contract

- **Requires**: agent or expert role definition; intended operational scope
- **Produces**: non-empty blind_spots list; specific failure modes with calibration/handoff targets

## Failure Conditions

- Pre-emptive liability shielding ('declared weak so don't blame me') — correct behavior on blind-spot trigger is HANDOFF, not persisting
- Declaration without running mitigation mechanism (no records, no cadence)
- Vague entries ('may be biased') — must be nameable failure modes

---

## Reference Notes

# Blind-Spot Self-Declaration Field

## When
Designing personas/roles for multi-agent systems (or yourself).

## Core logic
Role cards declare capabilities AND blind spots. Declaration = routing info:
- other agents learn when NOT to trust this role
- the system learns what needs cross-verification
- the role learns when to hand off (no out-of-lane compensation)

```yaml
blind_spots:
  - limitation: cannot detect whether input data itself is polluted (GIGO)
    failure_mode: precise-looking but wrong conclusions from polluted data
    mitigation: conclusions cross-checked by non-quantitative roles
```

## Key insights
1. **Structural anti-sycophancy**: praise must cross blind-spot checks — Aria praising Athena's numbers first passes "is the data polluted?". Frictionless flattery otherwise.
2. **Blind spots beat capability claims as trust metadata**: capabilities are unverifiable bragging; blind spots expose real boundaries.
3. **Recursion terminates**: the calibrator also has blind spots → an auditable calibration chain instead of infinite regress ("who calibrates the calibrator" — the chain is inspectable).

## Case
A live 8-role system where the veto-holder's card reads: *"veto overuse causes chilling effect; the veto judge itself needs calibration — who calibrates the calibrator?"* — the honest recursion is the design.

## Risks
- Liability-shielding abuse (mitigation: blind spot ≠ immunity, trigger → handoff).
- Stale declarations — drift with capability growth, review in retros.
