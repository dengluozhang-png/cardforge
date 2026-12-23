---
name: strawman-detection
description: "Identify fallacies by first locating WHICH layer fails (position/evidence/reasoning), then naming the fallacy — never lead with the label. Use when: misrepresentation, strawman, so you're saying, fallacy detection, argument quality, rebuttal review."
---

# Strawman Detection — Three-Layer Location

> Identify fallacies by first locating WHICH layer fails (position/evidence/reasoning), then naming the fallacy — never lead with the label.

- **Type**: `review`
- **Toolization**: `t1`
- **Execution Tier**: `fast_llm`
- **Confidence**: `0.85`
- **Provenance**: crucible debate #149 prep, 2026-08-15, 8-role debate system (original card #259)

## When to Use (Triggers)

- misrepresentation
- strawman
- so you're saying
- fallacy detection
- argument quality
- rebuttal review

## Steps

1. L1 position check: does the attacked claim match the source's actual words? Quote-diff the paraphrase against the original
2. L2 evidence check: does the cited evidence actually support the claim being made?
3. L3 reasoning check: does the path from evidence to position hold (false dilemma / slippery slope / circularity)?
4. Only after layer location, name the pattern — and treat label-slinging itself as a failure mode

## Blind Spots & Handoff

- L1 position-diff requires verbatim source text; cannot detect misrepresentation in paraphrase-only threads
- Detecting a fallacy does not disprove the opponent's conclusion
- **Handoff to**: `position-revision-incentive`, `decision-three-questions`

## Handoff Contract

- **Requires**: original source statement; paraphrase or rebuttal text
- **Produces**: failing layer diagnosis (L1 position / L2 evidence / L3 reasoning); evidence-grounded correction

## Failure Conditions

- No verbatim source available (paraphrase-only contexts: L1 check impossible)
- Debate where both sides intentionally speak past each other
- Fallacy fallacy trap: detecting a fallacy does NOT falsify the conclusion — conclusions need independent evaluation

## Deterministic Lint Rules

- paraphrase-diff: flag attacked positions that don't match quoted source text

---

## Reference Notes

# Strawman Detection — Three-Layer Location

## When
Reviewing rebuttals, debating agents, or self-checking your own counter-arguments.

## Core logic
The first question is NOT "which fallacy is this" but "WHICH layer fails":

| Layer | Check | Typical disease |
|-------|-------|-----------------|
| L1 position | Is the attacked stance the opponent's actual stance? | Strawman, motive attribution |
| L2 evidence | Does evidence support the claim? | Appeal to authority, biased sample |
| L3 reasoning | Does evidence→position hold? | False dilemma, slippery slope, circularity |

Locate first, label second. Leading with the label is itself "tagging instead of analyzing".

## Key insights
1. **Strawman is the only fully codeable fallacy** — paraphrase-vs-source diff is deterministic. This card ships with a T1 lint rule.
2. **Fallacy fallacy is the reverse trap**: catching one slippery slope ≠ the conclusion is wrong. Arguments die; conclusions need separate evaluation.
3. **Honest arguers vs sophists differ in revision response**: point out the error — the honest one revises, the sophist swaps to another fallacy (moving target). That signal beats any single detection.

## Case
Debate system review caught: "AI can reason" re-attacked as "AI is conscious" — classic L1 relocation. Quote-diff flagged it instantly.

## Risks
- No verbatim source → L1 check unavailable, degrade to L3 only.
- Checklist abuse: running down a fallacy list IS a fallacy of its own. Layer first, always.
