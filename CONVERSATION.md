# Nightshade Mile - conversation and work summary

This file records the work done so far for the Nightshade Mile project.
It is a handoff note for the new project folder.

## Objective

Nightshade Mile is a PvPvE club-district raid map. It is a full 3D scene.
The 22 WorldSmith generator prompts are part of the scene data.

## What was built

- Project root: NightshadeMileProject/ (copy of NightshadeMile/).
- Assets in nightshade_mile/: plan, runbook, 3 maps (svg+txt), 7 GM pack md files,
  glb/ (6 GLBs + passes.json/md; pass 5 adds the surrounding lower-city buildings),
  nightshade_mile asset docs.
- saved_items/NightshadeMile/: saved theme folder with 28 files.
- worldsmith_planner/: full planner package copy.
- all_generators.md, all_generators.json, all_generators.pdf: combined 22 generator prompts.
- renders/nightshade_mile_hero.png: 3D scene preview.
- bundle.pdf: GM bundle that now includes the combined generators.

## Commands (run from this project root)

- python -m worldsmith_planner.make_club_district_plan
- python -m worldsmith_planner.make_club_district_combined
- python -m worldsmith_planner.render_club_district_combined
- python -m worldsmith_planner.make_pdf_bundles NightshadeMile
- python -m worldsmith_planner.save_club_district_theme
- python -m worldsmith_planner.selfcheck_club_district  (58 of 58 pass, exit 0)
- python NightshadeMileProject/render_preview.py hero  (run from parent; or python render_preview.py hero from this root)

## WorldSmith status

No generator ran in WorldSmith yet. The user must log in to worldsmith.io.
Steps are in nightshade_mile/runbook_club_district.md and nightshade_mile/all_generators.md.
Item names: "NN <Generator> - Nightshade Mile", saved to My Creations > Saved Items > NightshadeMile.

## Notes

- The GLB now embeds the 22 combined generators as a Worldsmith Core node
  and in asset extras.
- The self-check scopes its theme-folder loop to NightshadeMile only.
- Original files also remain in the previous workspace folder.
