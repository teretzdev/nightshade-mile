"""Translation of planned requirements into Worldsmith-ready artifacts.

Worldsmith has no public API, so this module does two things:

1. ``to_payload`` — converts a Requirement into a JSON payload describing exactly
   what to enter in the Worldsmith web app: generator, input prompt, attached
   images / library creations, and output sections to generate.
2. ``emit_runbook`` — renders a human-readable markdown runbook the user follows
   in Worldsmith after logging in themselves (the agent never enters passwords).

An optional Playwright browser driver is exposed as ``BrowserDriver`` (guarded
import so the package imports without Playwright installed). It is deliberately
NOT wired to auto-login: the user opens a logged-in Chrome profile and the
driver can be pointed at it to semi-automate form entry. Credentials stay with
the user.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from .catalog import GeneratorCatalog
from .models import ImageRef, Plan, Requirement


@dataclass
class Payload:
    """A single Worldsmith generator invocation, ready for the user to paste in."""

    generator: str
    input_prompt: str
    input_images: List[Dict[str, str]]  # {path, purpose, mime}
    input_library: List[str]
    output_sections: List[str]
    depends_on: List[str]
    choices: List[Dict[str, Any]]
    notes: str = ""

    def to_dict(self) -> dict:
        return {
            "generator": self.generator,
            "input_prompt": self.input_prompt,
            "input_images": self.input_images,
            "input_library": self.input_library,
            "output_sections": self.output_sections,
            "depends_on": self.depends_on,
            "choices": self.choices,
            "notes": self.notes,
        }


@dataclass
class Runbook:
    """Human-readable execution notes for the Worldsmith web app."""

    title: str
    goal: str
    steps: List[str] = field(default_factory=list)
    payloads: List[Payload] = field(default_factory=list)

    def to_markdown(self) -> str:
        lines = [f"# {self.title}", "", f"**Goal:** {self.goal}", "",
                 "## How to run in Worldsmith (log in yourself)", "",
                 "1. Open Worldsmith and pick the generator named in each step.",
                 "2. Paste the input prompt into the generator's prompt box.",
                 "3. Under Input Settings, attach the listed images / library creations.",
                 "4. Under Output Settings, select the listed stat-block sections.",
                 "5. Generate, then edit the result in the sourcebook-style editor.",
                 "6. Copy the resulting creation id back if you want to track it.",
                 ""]
        for i, step in enumerate(self.steps, 1):
            lines.append(f"### Step {i}")
            lines.append("")
            lines.append(step)
            lines.append("")
        lines.append("## Payloads (machine-readable)")
        lines.append("```json")
        lines.append(json.dumps([p.to_dict() for p in self.payloads], indent=2))
        lines.append("```")
        return "\n".join(lines)


class WorldsmithAdapter:
    """Adapters between Plan/Requirement and Worldsmith input/output settings."""

    def __init__(self, catalog: Optional[GeneratorCatalog] = None):
        self.catalog = catalog or GeneratorCatalog()

    # -- single requirement --------------------------------------------- #
    def to_payload(self, requirement: Requirement) -> Payload:
        gen = requirement.generator
        self.catalog.validate(gen)  # raises ValueError if unknown

        # Sanity: images only where the generator accepts them.
        images = requirement.input_images
        if images and not self.catalog.accepts_images(gen):
            images = []  # drop images the generator cannot take

        out_sections = requirement.output_sections or self.catalog.output_sections(gen)

        return Payload(
            generator=gen,
            input_prompt=requirement.input_prompt,
            input_images=[{"path": im.path, "purpose": im.purpose, "mime": im.mime} for im in images],
            input_library=list(requirement.input_library),
            output_sections=out_sections,
            depends_on=list(requirement.depends_on),
            choices=[{"id": c.id, "label": c.label, "value": c.value} for c in requirement.choices],
            notes=requirement.notes,
        )

    # -- whole plan ----------------------------------------------------- #
    def plan_payloads(self, plan: Plan) -> List[Payload]:
        return [self.to_payload(r) for r in plan.requirements]

    def emit_runbook(self, plan: Plan, title: Optional[str] = None) -> Runbook:
        title = title or f"Worldsmith plan: {plan.goal[:60]}"
        payloads = self.plan_payloads(plan)
        steps: List[str] = []
        for payload, req in zip(payloads, plan.requirements):
            img_line = ", ".join(
                f"{im['path']} ({im['purpose']})" for im in payload.input_images
            ) or "(none)"
            lib_line = ", ".join(payload.input_library) or "(none)"
            sec_line = ", ".join(payload.output_sections) or "(default all)"
            dep_line = ", ".join(payload.depends_on) or "(none)"
            steps.append(
                f"**{payload.generator}** (depends on {dep_line}; priority {req.priority})\n"
                f"- Prompt: {payload.input_prompt}\n"
                f"- Input images: {img_line}\n"
                f"- Library creations: {lib_line}\n"
                f"- Output sections: {sec_line}\n"
                f"- Powers: {req.powers or '(none)'}\n"
                f"- Notes: {req.notes or '(none)'}"
            )
        return Runbook(title=title, goal=plan.goal, steps=steps, payloads=payloads)

    def plan_to_json(self, plan: Plan) -> str:
        return json.dumps(plan.to_dict(), indent=2)

    # -- optional browser driver (guarded import) ----------------------- #
    def browser_driver(self):
        """Return a Playwright-backed driver or None if Playwright is missing.

        The user must already be logged into Worldsmith in the browser; this
        driver only fills form fields, never credentials.
        """
        try:  # pragma: no cover - optional dependency
            from playwright.sync_api import sync_playwright
        except Exception:
            return None
        return _BrowserDriver(self.catalog)


class _BrowserDriver:
    """Semi-automated form filler for a user-logged-in Worldsmith session."""

    def __init__(self, catalog: GeneratorCatalog):
        self.catalog = catalog

    def run_headless_check(self) -> bool:
        """Return True if Playwright can launch (no login, no Worldsmith hit)."""
        try:  # pragma: no cover - environment dependent
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                browser.close()
            return True
        except Exception:
            return False
