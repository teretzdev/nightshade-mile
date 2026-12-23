# Nightshade Mile

Own project folder for the Nightshade Mile club-district raid theme.
Self-contained: the generator package and all Nightshade Mile files live here.

## Structure

- `nightshade_mile/` - plan, runbook, maps, GM pack and GLB models.
- `saved_items/NightshadeMile/` - the theme's save folder (WorldSmith: My Creations > Saved Items > NightshadeMile).
- `saved_items/NightshadeMile.json` - empty template.
- `worldsmith_planner/` - generator package (copy) so the plan runs from here.
- `pyproject.toml` - package metadata.

## Run the plan from this folder

```bash
cd NightshadeMile
python -m worldsmith_planner.make_club_district_plan
```

Writes `nightshade_mile/plan_club_district.json` (22 requirements) and
`nightshade_mile/runbook_club_district.md`.

Combine all 22 generator prompts into one file:

```bash
python -m worldsmith_planner.make_club_district_combined
```

Writes `nightshade_mile/all_generators.md` and `nightshade_mile/all_generators.json`.

Render the combined document to PDF:

```bash
python -m worldsmith_planner.render_club_district_combined
```

Writes `nightshade_mile/all_generators.pdf`.

Render the 3D scene to an image:

```bash
python NightshadeMile/render_preview.py hero
```

Writes `renders/nightshade_mile_hero.png`.

Other steps:

```bash
python -m worldsmith_planner.make_club_district_map
python -m worldsmith_planner.make_club_district_extras
python -m worldsmith_planner.make_club_district_interiors
python -m worldsmith_planner.make_club_district_arc
python -m worldsmith_planner.make_club_district_glb
python -m worldsmith_planner.save_club_district_theme
```

Self-check: `python -m worldsmith_planner.selfcheck_club_district`.
57 of 58 checks pass here; the one fail is the shared themes check, because
the other two themes (cyberpunk-city, TittyMountains) are not in this folder.

## Notes

- Separate from the shared `worldsmith_planner` project; work here does not touch it.
- Regenerate everything with the commands above.
