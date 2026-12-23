---
name: runtime-buildtime-separation
description: "One question splits safe from unsafe persona use: would CI break because of this role? Runtime roles are architectural debt; build-time roles are trust infrastructure. Use when: persona in CI, agent role dependency, accountability chain, commit signing, provenance, agent liability."
---

# Runtime/Build-time Role Separation

> One question splits safe from unsafe persona use: would CI break because of this role? Runtime roles are architectural debt; build-time roles are trust infrastructure.

- **Type**: `architecture`
- **Toolization**: `t3`
- **Execution Tier**: `human_gate`
- **Confidence**: `0.85`
- **Provenance**: crucible debate #149 Phase 2 emergence, 2026-08-15, 2S-grade contribution

## When to Use (Triggers)

- persona in CI
- agent role dependency
- accountability chain
- commit signing
- provenance
- agent liability

## Steps

1. Ask the split question: does this role name appear in the DEPENDENCY GRAPH? (system execution requires its performance to succeed)
2. If yes -> runtime role -> untestable, incomposable, CI-fails-on-mood -> remove from dependency graph
3. If no (it only marks source/warmth/blind spots) -> build-time role -> legal, keep as trust metadata
4. Enforce dual-chain separation: liability chain zero roles (commit author = human identity, legal responsibility = legal entity); trust chain explicit roles (provenance signatures)

## Blind Spots & Handoff

- Applies to capability-architecture domains only; does not cover companion/character-product domains
- Legal liability mapping depends on jurisdiction and organizational DCO policy
- **Handoff to**: `blind-spot-field`, `three-stage-reincarnation`

## Handoff Contract

- **Requires**: system dependency graph or workflow description; commit/accountability policy
- **Produces**: runtime vs build-time role classification; dual-chain separation checklist

## Failure Conditions

- Gray zone: contributors committing under role names — role names may enter commit MESSAGES, never the author field (DCO)
- Layer erosion at scale: external brand personas invading internal architecture (PR pressure) — requires standing architecture review
- Moral overreach: runtime roles are not evil, just unauditable — in companion products the role IS the product; this separation applies to capability-architecture domains only

---

## Reference Notes

# Runtime/Build-time Role Separation

## When
Architecture reviews of agent systems; CONTRIBUTING design; auditing multi-agent product narratives.

## Core logic
The same role name is two different things:

| | Runtime role ❌ | Build-time role ✅ |
|---|----------------|--------------------|
| Essence | capability container: execution depends on performance quality | metadata: provenance, signature, tempering record |
| Testability | untestable (personality has no assertions) | auditable (provenance chain) |
| Failure mode | CI breaks on 'mood'; undebbugable advice | traceable signatures |
| Liability semantics | wrong attribution ("Crit approved it" is void) | correct attribution (who tempered this card) |

**The one question**: would CI break because of this role?

## Key insights
1. **Dual-chain separation** (corollary): liability chain zero roles (Brookings: anthropomorphic terms create accountability gaps); trust chain explicit roles. Mixing the chains = reading "who tempered it" as "who guarantees it".
2. **Engineering amnesty for 'personas are dead'**: the narrative only wars on runtime roles; build-time roles ARE the trust infrastructure of open source (git history is a build-time role system).
3. Companion-domain exemption: where the role is the product, this card's verdict does not apply.

## Case
Live system: debate archive contributors = role names (trust chain ✅); git commits = human accounts (liability chain ✅). Dual-chain already running — this card just named it.

## Risks
- Role-name commits (author field must be human).
- Erosion under PR pressure as orgs scale.
