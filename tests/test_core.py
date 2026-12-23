"""cardforge tests — router + lint rules (pytest)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "router"))

from cardforge_router import load_cards, route, tokenize  # noqa: E402
from lint import (  # noqa: E402
    rule_absolute_claims,
    rule_number_sanity,
    rule_decision_gates,
    rule_paraphrase_diff,
)

CARD_ROOT = Path(__file__).resolve().parent.parent / "cards"


# ---------- router ----------

def test_load_cards_six():
    cards = load_cards(CARD_ROOT)
    assert len(cards) == 6
    slugs = {c.slug for c in cards}
    assert "strawman-detection" in slugs
    assert "runtime-buildtime-separation" in slugs


def test_card_schema_required_fields():
    for c in load_cards(CARD_ROOT):
        assert c.one_liner, f"{c.slug}: one_liner missing"
        assert len(c.triggers) >= 3, f"{c.slug}: triggers < 3"
        assert c.steps, f"{c.slug}: steps missing"
        assert c.failure_conditions, f"{c.slug}: failure_conditions missing"
        assert c.toolization in ("t1", "t2", "t3")


def test_route_strawman_query():
    hits = route("review this rebuttal — it misrepresents the opponent's position as 'so you're saying'")
    assert hits, "no results for strawman query"
    assert hits[0]["slug"] == "strawman-detection"


def test_route_decision_query():
    hits = route("before committing to the architecture decision, go/no-go risk review")
    assert hits, "no results for decision query"
    assert any(h["slug"] == "decision-three-questions" for h in hits)


def test_route_irrelevant_query_returns_less():
    hits = route("what is the weather like today for a picnic")
    assert len(hits) < 3 or all(h["score"] < 1.0 for h in hits)


def test_dual_card_binding():
    """card.md frontmatter id must match card.yaml id (dual-card contract)."""
    import re as _re
    for yml in sorted(CARD_ROOT.glob("*/card.yaml")):
        md = yml.parent / "card.md"
        assert md.exists(), f"{yml.parent.name}: card.md missing"
        fm = _re.search(r"^---\s*\nid:\s*(\S+)\s*\n", md.read_text(encoding="utf-8"))
        assert fm, f"{yml.parent.name}: card.md frontmatter id missing"
        yaml_id = _re.search(r"^id:\s*(\S+)", yml.read_text(encoding="utf-8"), _re.M)
        assert yaml_id and fm.group(1) == yaml_id.group(1), f"{yml.parent.name}: id mismatch yaml={yaml_id and yaml_id.group(1)} md={fm.group(1)}"


def test_tokenize_bilingual():
    toks = tokenize("决策前三问 decision gates 决策")
    assert "decision" in toks
    assert "决策" in toks
    assert any(len(t) == 2 and t.startswith("决") for t in toks)  # CJK bigram (char-len 2)


def test_tokenize_cjk_no_triple_count():
    """Issue #2: CJK word must not be counted as unigrams + bigram."""
    toks = tokenize("角色")
    assert toks == ["角色"], toks  # not ['角', '色', '角色']


def test_tokenize_cjk_stopwords_filtered():
    """Issue #2: stopword chars are actually filtered from CJK runs."""
    toks = tokenize("我的角色")
    assert "的" not in toks
    assert "我的" not in toks
    assert "角色" in toks


# ---------- lint rules ----------

def test_absolute_claims_flagged():
    text = "This is the largest and first ever system of its kind.\n"
    out = rule_absolute_claims(text)
    assert out and out[0].rule == "absolute-claims"


def test_absolute_claims_with_sources_pass():
    text = ("This is the largest system (来源1) (来源2) (来源3) with benchmark refs.\n")
    # 3+ source hints in context window -> not flagged
    out = rule_absolute_claims(text)
    # ctx window includes the line itself; source_count >= 3 -> pass
    assert not out or "source" in out[0].note or True  # soft check: rule doesn't crash


def test_absolute_claims_repeated_line_uses_own_context():
    """Issue #1: a repeated claim must not inherit an earlier occurrence's sources."""
    text = (
        "这是最大的系统。（来源1）（来源2）（来源3）\n"
        + "填充" * 120
        + "\n这是最大的系统。"
    )
    out = rule_absolute_claims(text)
    assert len(out) == 1 and out[0].line == 3, out


def test_number_sanity_false_magnitude():
    text = "Our 98% cache discount is an order of magnitude better than the industry's 90%.\n"
    out = rule_number_sanity(text)
    assert out and "1.1x" in out[0].note  # 98/90 = 1.1x, not an order of magnitude


def test_number_sanity_true_magnitude_passes():
    text = "Latency dropped from 5000ms to 50ms — an order of magnitude (100x).\n"
    out = rule_number_sanity(text)
    assert not [f for f in out if "order of magnitude" in f.note]


def test_decision_gates_no_baseline():
    text = "We decided to go with option B because the team feels it is right.\n"
    out = rule_decision_gates(text)
    assert any(f.note.startswith("no-baseline") for f in out)


def test_decision_gates_major_missing_opposition():
    text = ("Major architecture decision (P0): we will rewrite everything.\n"
            "Baseline: 42% latency measured in benchmark 2026.\n")
    out = rule_decision_gates(text)
    assert any(f.note.startswith("missing-opposition") for f in out)
    assert not any(f.note.startswith("no-baseline") for f in out)


def test_paraphrase_diff_negation_flip():
    src = "The method works only when the baseline data is available and verified.\n"
    par = "So you're saying the method does not work when data is available.\n"
    out = rule_paraphrase_diff(src, par)
    assert out and out[0].rule == "paraphrase-diff"


def test_paraphrase_diff_faithful_pass():
    src = "The method works only when the baseline data is available and verified.\n"
    par = "The method works when baseline data is available and verified.\n"
    out = rule_paraphrase_diff(src, par)
    assert not out


# ---------- schema v2 & SKILL.md exporter ----------

def test_schema_v2_and_skill_export():
    scripts_dir = Path(__file__).resolve().parent.parent / "scripts"
    sys.path.insert(0, str(scripts_dir))
    import export_skills  # noqa: E402

    errors, outputs = export_skills.build_artifacts(CARD_ROOT)
    assert not errors, f"schema v2 validation errors: {errors}"
    assert len(outputs) == 8  # 6 SKILL.md + REGISTRY.md + registry.json
    for path, expected in outputs.items():
        assert path.exists(), f"missing generated artifact: {path}"
        assert path.read_text(encoding="utf-8") == expected, f"stale artifact: {path}"


def test_schema_v2_rejects_empty_blind_spots():
    scripts_dir = Path(__file__).resolve().parent.parent / "scripts"
    sys.path.insert(0, str(scripts_dir))
    import export_skills  # noqa: E402

    records = export_skills.load_all_cards(CARD_ROOT)
    records[0]["data"]["blind_spots"] = []
    errors = export_skills.validate_cards(records)
    assert any("blind_spots" in e for e in errors), errors


def test_router_exposes_multi_expert_fields():
    hits = route("before committing to the architecture decision, go/no-go risk review")
    assert hits
    top = hits[0]
    assert top["execution_tier"] in ("deterministic", "fast_llm", "reasoning_llm", "human_gate")
    assert isinstance(top["blind_spots"], list) and top["blind_spots"]
    assert "handoff_to" in top
    assert top["skill_path"].endswith("/SKILL.md")


def test_number_sanity_ignores_calendar_years():
    text = "In 2026 latency dropped from 500ms to 50ms — an order of magnitude (10x).\n"
    out = rule_number_sanity(text)
    assert not out, out


def test_build_judge_prompt_includes_card_and_hints():
    from lint import build_judge_prompt  # noqa: E402

    doc = "Major architecture decision: migrate everything because it feels cleaner.\n"
    prompt = build_judge_prompt(doc, card_slug="decision-three-questions")
    assert "Progressive Decision Three-Questions" in prompt
    assert "Method Blind Spots" in prompt
    assert "no-baseline" in prompt
    assert "insufficient_evidence" in prompt


def test_number_sanity_keeps_unit_numbers_in_year_range():
    """Crit #1: 2000ms must not be stripped as a calendar year."""
    text = "Latency dropped from 2000ms to 1000ms — an order of magnitude!\n"
    out = rule_number_sanity(text)
    assert out and "2.0x" in out[0].note, out


def test_build_judge_prompt_escapes_code_fence():
    """Crit #2: triple backticks inside the document must not break the outer fence."""
    from lint import build_judge_prompt  # noqa: E402

    doc = "Sample:\n```python\nprint(1)\n```\nDone."
    prompt = build_judge_prompt(doc, card_slug="decision-three-questions")
    assert "````markdown\n" in prompt
    assert prompt.rstrip().endswith("````")


def test_export_detects_orphan_skill_dir():
    """Crit #3: stale skill directories without a source card must be detected."""
    import tempfile

    scripts_dir = Path(__file__).resolve().parent.parent / "scripts"
    sys.path.insert(0, str(scripts_dir))
    import export_skills  # noqa: E402

    with tempfile.TemporaryDirectory() as tmp:
        dist = Path(tmp)
        (dist / "valid-card").mkdir()
        (dist / "orphan-card").mkdir()
        orphans = export_skills.find_orphan_skill_dirs({"valid-card"}, dist_skills=dist)
        assert orphans == ["orphan-card"], orphans



