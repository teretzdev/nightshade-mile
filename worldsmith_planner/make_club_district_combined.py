"""Combine all 22 Nightshade Mile generators into one file.

Reads nightshade_mile/plan_club_district.json and writes one combined document:
  - nightshade_mile/all_generators.md  (human-readable, one step per generator)
  - nightshade_mile/all_generators.json (machine-readable, same data)

Run from the NightshadeMile folder:
    python -m worldsmith_planner.make_club_district_combined
"""

from __future__ import annotations

import json
from pathlib import Path

from .make_club_district_plan import SAVE_PATH

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "nightshade_mile"
PLAN = SRC / "plan_club_district.json"
OUT_MD = SRC / "all_generators.md"
OUT_JSON = SRC / "all_generators.json"


def item_name(step: int, generator: str) -> str:
    return f"{step:02d} {generator} - Nightshade Mile"


def main() -> None:
    plan = json.loads(PLAN.read_text(encoding="utf-8"))
    by_id = {r["id"]: r for r in plan["requirements"]}
    order = plan.get("order") or list(by_id)
    order = [rid for rid in order if rid in by_id]

    steps = []
    for step, rid in enumerate(order, 1):
        r = by_id[rid]
        steps.append({
            "step": step,
            "id": rid,
            "item_name": item_name(step, r["generator"]),
            "generator": r["generator"],
            "prompt": r["input_prompt"],
            "output_sections": r.get("output_sections", []),
            "depends_on": r.get("depends_on", []),
            "priority": r.get("priority", 2),
            "save_path": SAVE_PATH,
        })

    combined = {
        "theme": "Nightshade Mile",
        "goal": plan["goal"],
        "generator_count": len(steps),
        "save_path": SAVE_PATH,
        "combined_prompt": "\n\n".join(
            f"[{s['step']:02d} {s['generator']}]\n{s['prompt']}" for s in steps
        ),
        "generators": steps,
    }
    OUT_JSON.write_text(
        json.dumps(combined, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    lines = [
        "# Nightshade Mile — all 22 generators combined",
        "",
        f"**Goal:** {plan['goal']}",
        "",
        f"**Save every result to:** {SAVE_PATH}",
        "",
        f"**Generators in this file:** {len(steps)}",
        "",
        "## Steps at a glance",
        "",
        "| Step | Generator | Item name | Depends on |",
        "| --- | --- | --- | --- |",
    ]
    for s in steps:
        deps = ", ".join(s["depends_on"]) or "-"
        lines.append(
            f"| {s['step']} | {s['generator']} | `{s['item_name']}` | {deps} |"
        )
    lines += ["", "## All 22 prompts (paste one at a time, in order)", ""]
    for s in steps:
        lines += [
            f"### Step {s['step']} — {s['generator']}",
            "",
            f"**Item name:** `{s['item_name']}`",
            "",
            f"**Save to:** {s['save_path']}",
            "",
            f"**Depends on:** {', '.join(s['depends_on']) or '(none)'}",
            "",
            f"**Output sections:** {', '.join(s['output_sections'])}",
            "",
            "**Prompt:**",
            "",
            "```text",
            s["prompt"],
            "```",
            "",
        ]
    lines += [
        "## Combined prompt (all 22 together)",
        "",
        "```text",
        combined["combined_prompt"],
        "```",
        "",
    ]
    OUT_MD.write_text("\n".join(lines), encoding="utf-8")

    print(f"Combined {len(steps)} generators.")
    print(f"Wrote {OUT_MD}")
    print(f"Wrote {OUT_JSON}")


if __name__ == "__main__":
    main()
