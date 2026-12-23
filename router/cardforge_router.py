#!/usr/bin/env python3
"""cardforge router — route a question to method cards.

Three layers (zero-dependency core):
  1. trigger match  — exact/substring hits on card `triggers`
  2. tf-idf match   — semantic similarity over one_liner + triggers + steps
  3. related boost  — cards linked from top hits get a relevance bonus

Embedding backend is pluggable (P1.5): implement `EmbeddingBackend.search()`.

Usage:
  python3 router/cardforge_router.py "should we rewrite our db in rust?"
  python3 router/cardforge_router.py "..." --json
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import sys
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

CARD_ROOT = Path(__file__).resolve().parent.parent / "cards"
_TOKEN_RE = re.compile(r"[a-zA-Z][a-zA-Z0-9_-]{1,}|[\u4e00-\u9fff]+")
_CJK_RE = re.compile(r"[\u4e00-\u9fff]")
_STOPWORDS = frozenset(
    "the a an and or of to in on for is are was were be been with without what which who "
    "how why when where this that these those it its as at by from not no do does did "
    "have has had will would can could should may might must about into over under more "
    "most less least like just also than then there their them they you your we our us "
    "i me my mine today very much many some any every each other another such only own "
    "same so if because while during before after above below up down out off again further "
    .split()
)
# Chinese function characters; kept as a set of single chars (no whitespace in CJK,
# so they cannot be represented as space-separated words).
_CJK_STOPCHARS = frozenset("的是了在和不也有这那之与及其或被把为一个")


def tokenize(text: str) -> list[str]:
    """Latin words + CJK bigrams, stopwords removed (lightweight bilingual).

    CJK runs skip stopword characters and emit bigrams only (a single-char
    run is kept as a unigram). Unigrams and bigrams are never emitted
    together, avoiding triple-counting each two-character CJK word.
    """
    out: list[str] = []
    for m in _TOKEN_RE.findall(text.lower()):
        if not _CJK_RE.match(m):
            if m not in _STOPWORDS:
                out.append(m)
            continue
        # CJK run -> bigrams only (no unigrams + bigrams double counting).
        # Stopword chars are checked per character so they actually filter CJK.
        for i in range(len(m)):
            if m[i] in _CJK_STOPCHARS:
                continue
            if i + 1 < len(m) and m[i + 1] not in _CJK_STOPCHARS:
                out.append(m[i] + m[i + 1])
            elif len(m) == 1:
                out.append(m[i])
    return out


@dataclass
class Card:
    slug: str
    name: str
    one_liner: str
    triggers: list[str]
    steps: list[str]
    toolization: str
    related: list[str]
    source: str = ""
    failure_conditions: list[str] = field(default_factory=list)
    execution_tier: str = "reasoning_llm"
    blind_spots: list[str] = field(default_factory=list)
    handoff_to: list[str] = field(default_factory=list)
    handoff_requires: list[str] = field(default_factory=list)
    handoff_produces: list[str] = field(default_factory=list)

    @property
    def doc(self) -> str:
        return " ".join([self.one_liner, *self.triggers, *self.steps])


def load_cards(root: Path = CARD_ROOT) -> list[Card]:
    """Load card.yaml files using the shared flat YAML parser in scripts/export_skills.py."""
    scripts_dir = Path(__file__).resolve().parent.parent / "scripts"
    if str(scripts_dir) not in sys.path:
        sys.path.insert(0, str(scripts_dir))
    from export_skills import parse_flat_yaml

    cards: list[Card] = []
    for yml in sorted(root.glob("*/card.yaml")):
        data = parse_flat_yaml(yml.read_text(encoding="utf-8"), yml)
        cards.append(
            Card(
                slug=data.get("id", yml.parent.name),
                name=data.get("name", yml.parent.name),
                one_liner=data.get("one_liner", ""),
                triggers=data.get("triggers", []),
                steps=data.get("steps", []),
                toolization=data.get("toolization", "t3"),
                related=data.get("related", []),
                source=data.get("source", ""),
                failure_conditions=data.get("failure_conditions", []),
                execution_tier=data.get("execution_tier", "reasoning_llm"),
                blind_spots=data.get("blind_spots", []),
                handoff_to=data.get("handoff_to", []),
                handoff_requires=data.get("handoff_requires", []),
                handoff_produces=data.get("handoff_produces", []),
            )
        )
    if not cards:
        raise SystemExit(f"no cards found under {root}")
    return cards


def trigger_score(question: str, card: Card) -> float:
    q = question.lower()
    hits = sum(1 for t in card.triggers if t.lower() in q)
    return hits / max(1, len(card.triggers)) if hits else 0.0


def tfidf_scores(question: str, cards: list[Card]) -> dict[str, float]:
    docs = {c.slug: Counter(tokenize(c.doc)) for c in cards}
    q = Counter(tokenize(question))
    n = len(cards)
    df: Counter = Counter()
    for d in docs.values():
        for term in d:
            df[term] += 1
    scores: dict[str, float] = {}
    for slug, d in docs.items():
        s = 0.0
        for term, qf in q.items():
            if term in d and df[term] < n:  # term in corpus but not universal
                idf = math.log(n / df[term]) + 1.0
                s += qf * idf * d[term]
        norm = math.sqrt(sum(v * v for v in d.values())) or 1.0
        scores[slug] = s / norm
    return scores


def route(question: str, top_k: int = 3) -> list[dict]:
    cards = load_cards()
    by_slug = {c.slug: c for c in cards}

    trig = {c.slug: trigger_score(question, c) for c in cards}
    tfidf = tfidf_scores(question, cards)

    combined = {}
    for c in cards:
        combined[c.slug] = 2.0 * trig[c.slug] + tfidf.get(c.slug, 0.0)

    # related boost: cards linked from top-2 raw hits gain 0.5x their linker's score
    ranked = sorted(combined.items(), key=lambda kv: kv[1], reverse=True)
    for slug, score in ranked[:2]:
        if score <= 0:
            continue
        for rel in by_slug[slug].related:
            if rel in combined:
                combined[rel] += 0.5 * score

    final = sorted(combined.items(), key=lambda kv: kv[1], reverse=True)[:top_k]
    out = []
    for slug, score in final:
        if score < 0.15:  # relevance floor: irrelevant queries should return empty, not noise
            break
        c = by_slug[slug]
        out.append(
            {
                "slug": slug,
                "name": c.name,
                "score": round(score, 4),
                "toolization": c.toolization,
                "execution_tier": c.execution_tier,
                "one_liner": c.one_liner,
                "blind_spots": c.blind_spots,
                "handoff_to": c.handoff_to,
                "path": str(CARD_ROOT / slug),
                "skill_path": f"dist/skills/{slug}/SKILL.md",
            }
        )
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description="cardforge method-card router (offline fallback)")
    ap.add_argument("question")
    ap.add_argument("--top-k", type=int, default=3)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    results = route(args.question, args.top_k)
    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        if not results:
            print("no matching cards")
            return
        for r in results:
            handoff = f" -> handoff: {', '.join(r['handoff_to'])}" if r["handoff_to"] else ""
            print(
                f"[{r['toolization']:>2} | {r['execution_tier']}] "
                f"{r['score']:>8.4f}  {r['slug']}  — {r['name']}{handoff}"
            )


if __name__ == "__main__":
    main()
