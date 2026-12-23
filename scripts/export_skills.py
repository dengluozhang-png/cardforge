#!/usr/bin/env python3
"""cardforge exporter — validate v2.0 cards and compile SKILL.md + registry.

Zero external dependencies (Python 3.9+ stdlib only).

Outputs:
  dist/skills/<slug>/SKILL.md   Standard Agent Skill (progressive disclosure)
  cards/REGISTRY.md             Compact multi-expert routing table for orchestrators
  cards/registry.json           Machine-readable manifest for agent frameworks/MCP

Usage:
  python3 scripts/export_skills.py           # validate and generate outputs
  python3 scripts/export_skills.py --check   # validate and verify outputs are up to date
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CARD_ROOT = ROOT / "cards"
DIST_SKILLS = ROOT / "dist" / "skills"
REGISTRY_MD = CARD_ROOT / "REGISTRY.md"
REGISTRY_JSON = CARD_ROOT / "registry.json"

VALID_TYPE_MAIN = {"decision", "review", "debate", "design", "architecture", "analysis"}
VALID_TOOLIZATION = {"t1", "t2", "t3"}
VALID_EXECUTION_TIER = {"deterministic", "fast_llm", "reasoning_llm", "human_gate"}
REQUIRED_LIST_FIELDS = ("triggers", "steps", "failure_conditions", "blind_spots")
REQUIRED_STR_FIELDS = ("id", "name", "one_liner", "type_main", "toolization", "source", "execution_tier")

_FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n?", re.S)


def parse_flat_yaml(text: str, path: Path) -> dict:
    """Parse cardforge's flat YAML subset (scalars, inline lists, block lists)."""
    data: dict = {}
    current_list: str | None = None
    for lineno, raw in enumerate(text.splitlines(), 1):
        line = raw.rstrip()
        if not line or line.lstrip().startswith("#"):
            continue
        m = re.match(r"^(\w[\w_]*):\s*(.*)$", line)
        if m and not line.startswith((" ", "-")):
            key, val = m.group(1), m.group(2).strip()
            if val.startswith("[") and val.endswith("]"):
                inner = val[1:-1].strip()
                if not inner:
                    data[key] = []
                else:
                    parts = re.findall(r'\s*(?:"([^"]*)"|\'([^\']*)\'|([^,]+))', inner)
                    data[key] = [
                        (p[0] or p[1] or p[2].strip())
                        for p in parts
                        if (p[0] or p[1] or p[2].strip())
                    ]
                current_list = None
            elif val == "":
                data[key] = []
                current_list = key
            else:
                if (val.startswith('"') and val.endswith('"')) or (
                    val.startswith("'") and val.endswith("'")
                ):
                    val = val[1:-1]
                data[key] = val
                current_list = None
        elif line.lstrip().startswith("- ") and current_list is not None:
            item = line.lstrip()[2:].strip()
            if (item.startswith('"') and item.endswith('"')) or (
                item.startswith("'") and item.endswith("'")
            ):
                item = item[1:-1]
            data[current_list].append(item)
        else:
            raise ValueError(f"{path}:{lineno}: unsupported YAML syntax: {raw!r}")
    return data


def split_frontmatter(md_text: str) -> tuple[dict[str, str], str]:
    """Return (frontmatter key/value map, body without frontmatter)."""
    m = _FRONTMATTER_RE.match(md_text)
    if not m:
        return {}, md_text
    fm: dict[str, str] = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            fm[k.strip()] = v.strip().strip('"').strip("'")
    return fm, md_text[m.end():].lstrip("\n")


def load_all_cards(card_root: Path = CARD_ROOT) -> list[dict]:
    """Load paired card.yaml + card.md records from cards/*/."""
    records: list[dict] = []
    for yml_path in sorted(card_root.glob("*/card.yaml")):
        md_path = yml_path.parent / "card.md"
        data = parse_flat_yaml(yml_path.read_text(encoding="utf-8"), yml_path)
        md_text = md_path.read_text(encoding="utf-8") if md_path.exists() else ""
        fm, body = split_frontmatter(md_text)
        records.append(
            {
                "dir_name": yml_path.parent.name,
                "yaml_path": yml_path,
                "md_path": md_path,
                "data": data,
                "md_exists": md_path.exists(),
                "md_frontmatter": fm,
                "md_body": body.strip(),
            }
        )
    return records


def validate_cards(records: list[dict]) -> list[str]:
    """Validate cards against schema v2.0. Return list of error strings."""
    errors: list[str] = []
    if not records:
        return ["no cards found under cards/"]

    ids: set[str] = set()
    for rec in records:
        d = rec["data"]
        slug = rec["dir_name"]
        cid = d.get("id", "")
        if cid in ids:
            errors.append(f"{slug}: duplicate id {cid!r}")
        if cid:
            ids.add(cid)

        for field in REQUIRED_STR_FIELDS:
            val = d.get(field)
            if not isinstance(val, str) or not val.strip():
                errors.append(f"{slug}: missing or empty required field '{field}'")

        if cid and cid != slug:
            errors.append(f"{slug}: card.yaml id '{cid}' does not match directory name")

        if not rec["md_exists"]:
            errors.append(f"{slug}: missing paired card.md")
        elif rec["md_frontmatter"].get("id") != cid:
            errors.append(
                f"{slug}: card.md frontmatter id '{rec['md_frontmatter'].get('id')}' "
                f"does not match card.yaml id '{cid}'"
            )

        for field in REQUIRED_LIST_FIELDS:
            val = d.get(field)
            if not isinstance(val, list) or not val:
                errors.append(f"{slug}: required list field '{field}' must be non-empty")
        if len(d.get("triggers") or []) < 3:
            errors.append(f"{slug}: 'triggers' must contain at least 3 entries")

        if d.get("type_main") not in VALID_TYPE_MAIN:
            errors.append(f"{slug}: invalid type_main {d.get('type_main')!r}")
        if d.get("toolization") not in VALID_TOOLIZATION:
            errors.append(f"{slug}: invalid toolization {d.get('toolization')!r}")
        if d.get("execution_tier") not in VALID_EXECUTION_TIER:
            errors.append(f"{slug}: invalid execution_tier {d.get('execution_tier')!r}")

        try:
            conf = float(d.get("confidence", ""))
            if not (0.0 <= conf <= 1.0):
                errors.append(f"{slug}: confidence {conf} outside [0.0, 1.0]")
        except (TypeError, ValueError):
            errors.append(f"{slug}: invalid confidence {d.get('confidence')!r}")

    for rec in records:
        d = rec["data"]
        slug = rec["dir_name"]
        for ref_field in ("related", "handoff_to"):
            for ref in d.get(ref_field) or []:
                if ref not in ids:
                    errors.append(f"{slug}: {ref_field} references unknown card '{ref}'")
    return errors


def _yaml_quote(value: str) -> str:
    escaped = value.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def render_skill_md(rec: dict) -> str:
    """Compile a card pair into a standard SKILL.md document."""
    d = rec["data"]
    triggers = ", ".join(d.get("triggers", []))
    desc = f"{d['one_liner']} Use when: {triggers}."

    lines = [
        "---",
        f"name: {d['id']}",
        f"description: {_yaml_quote(desc)}",
        "---",
        "",
        f"# {d['name']}",
        "",
        f"> {d['one_liner']}",
        "",
        f"- **Type**: `{d['type_main']}`",
        f"- **Toolization**: `{d['toolization']}`",
        f"- **Execution Tier**: `{d['execution_tier']}`",
        f"- **Confidence**: `{d['confidence']}`",
        f"- **Provenance**: {d['source']}",
        "",
        "## When to Use (Triggers)",
        "",
        *[f"- {t}" for t in d.get("triggers", [])],
        "",
        "## Steps",
        "",
        *[f"{i}. {s}" for i, s in enumerate(d.get("steps", []), 1)],
        "",
        "## Blind Spots & Handoff",
        "",
        *[f"- {b}" for b in d.get("blind_spots", [])],
    ]
    handoff_to = d.get("handoff_to") or []
    if handoff_to:
        lines.append(f"- **Handoff to**: {', '.join(f'`{h}`' for h in handoff_to)}")

    requires = d.get("handoff_requires") or []
    produces = d.get("handoff_produces") or []
    if requires or produces:
        lines += ["", "## Handoff Contract", ""]
        if requires:
            lines.append(f"- **Requires**: {'; '.join(requires)}")
        if produces:
            lines.append(f"- **Produces**: {'; '.join(produces)}")

    lines += [
        "",
        "## Failure Conditions",
        "",
        *[f"- {f}" for f in d.get("failure_conditions", [])],
    ]

    lint_rules = d.get("lint_rules") or []
    if lint_rules:
        lines += ["", "## Deterministic Lint Rules", "", *[f"- {r}" for r in lint_rules]]

    if rec["md_body"]:
        lines += ["", "---", "", "## Reference Notes", "", rec["md_body"]]

    return "\n".join(lines).rstrip() + "\n"


def render_registry_md(records: list[dict]) -> str:
    """Render a compact routing table for multi-expert orchestrators."""
    lines = [
        "# Cardforge Multi-Expert Registry",
        "",
        "> Auto-generated by `python3 scripts/export_skills.py`. Do not edit by hand.",
        "> Load full instructions from `dist/skills/<id>/SKILL.md` only when a card is selected.",
        "",
        "| ID | Tier | Tool | One-liner | Blind Spots (handoff triggers) | Handoff To |",
        "|----|------|------|-----------|-------------------------------|------------|",
    ]
    for rec in records:
        d = rec["data"]
        blind = "; ".join(d.get("blind_spots", []))
        handoff = ", ".join(f"`{h}`" for h in d.get("handoff_to") or []) or "—"
        lines.append(
            f"| `{d['id']}` | `{d['execution_tier']}` | `{d['toolization']}` "
            f"| {d['one_liner'].replace('|', '/')} "
            f"| {blind.replace('|', '/')} | {handoff} |"
        )
    return "\n".join(lines) + "\n"


def render_registry_json(records: list[dict]) -> str:
    """Render machine-readable registry manifest."""
    payload = {
        "schema_version": "2.0",
        "cards": [
            {
                "id": rec["data"]["id"],
                "name": rec["data"]["name"],
                "one_liner": rec["data"]["one_liner"],
                "type_main": rec["data"]["type_main"],
                "type_sub": rec["data"].get("type_sub", []),
                "triggers": rec["data"]["triggers"],
                "toolization": rec["data"]["toolization"],
                "execution_tier": rec["data"]["execution_tier"],
                "blind_spots": rec["data"]["blind_spots"],
                "handoff_to": rec["data"].get("handoff_to", []),
                "handoff_requires": rec["data"].get("handoff_requires", []),
                "handoff_produces": rec["data"].get("handoff_produces", []),
                "related": rec["data"].get("related", []),
                "confidence": float(rec["data"]["confidence"]),
                "skill_path": f"dist/skills/{rec['data']['id']}/SKILL.md",
            }
            for rec in records
        ],
    }
    return json.dumps(payload, ensure_ascii=False, indent=2) + "\n"


def find_orphan_skill_dirs(expected_ids: set[str], dist_skills: Path = DIST_SKILLS) -> list[str]:
    """Return sorted directory names under dist_skills that have no source card."""
    if not dist_skills.exists():
        return []
    return sorted(
        p.name for p in dist_skills.iterdir() if p.is_dir() and p.name not in expected_ids
    )


def build_artifacts(
    card_root: Path = CARD_ROOT,
    dist_skills: Path = DIST_SKILLS,
    registry_md: Path = REGISTRY_MD,
    registry_json: Path = REGISTRY_JSON,
) -> tuple[list[str], dict[Path, str]]:
    """Validate cards and return (errors, expected file map)."""
    records = load_all_cards(card_root)
    errors = validate_cards(records)
    if errors:
        return errors, {}
    outputs: dict[Path, str] = {}
    for rec in records:
        out_path = dist_skills / rec["data"]["id"] / "SKILL.md"
        outputs[out_path] = render_skill_md(rec)
    outputs[registry_md] = render_registry_md(records)
    outputs[registry_json] = render_registry_json(records)
    return [], outputs


def main() -> None:
    import shutil

    ap = argparse.ArgumentParser(description="Validate v2.0 cards and export SKILL.md + registry")
    ap.add_argument("--check", action="store_true", help="verify outputs are up to date without writing")
    args = ap.parse_args()

    errors, outputs = build_artifacts()
    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        sys.exit(1)

    expected_ids = {p.parent.name for p in outputs if p.name == "SKILL.md"}
    orphans = find_orphan_skill_dirs(expected_ids, DIST_SKILLS)

    if args.check:
        stale: list[str] = []
        for path, content in sorted(outputs.items()):
            if not path.exists() or path.read_text(encoding="utf-8") != content:
                stale.append(str(path.relative_to(ROOT)))
        for orphan in orphans:
            stale.append(f"{(DIST_SKILLS / orphan).relative_to(ROOT)} (orphan)")
        if stale:
            print(
                "Generated artifacts are out of date. Run `python3 scripts/export_skills.py`:\n  - "
                + "\n  - ".join(stale),
                file=sys.stderr,
            )
            sys.exit(1)
        print(f"OK: validated {len(expected_ids)} card(s) and verified generated SKILL.md + registry.")
        return

    for orphan in orphans:
        shutil.rmtree(DIST_SKILLS / orphan)
    for path, content in sorted(outputs.items()):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    removed_msg = f" (removed {len(orphans)} orphan dir(s))" if orphans else ""
    print(
        f"Exported {len(expected_ids)} SKILL.md file(s), "
        f"{REGISTRY_MD.relative_to(ROOT)}, and {REGISTRY_JSON.relative_to(ROOT)}{removed_msg}."
    )


if __name__ == "__main__":
    main()
