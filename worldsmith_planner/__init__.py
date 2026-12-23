"""worldsmith-planner: turn goals into Worldsmith-interpretable generator requirements.

Worldsmith (worldsmith.io) is a web app with no public API. This package plans what
to generate there: it takes a goal (+ images + choices), breaks it into individual
requirements mapped to Worldsmith generators, orders them as a dependency DAG, and
emits Worldsmith-ready payloads (prompt, input images/library creations, output
stat-block sections) plus a runbook the user executes in-app after logging in.
"""

from .models import (
    Requirement,
    ImageRef,
    Choice,
    Plan,
    GeneratorCatalogEntry,
    GENERATORS,
)
from .catalog import GeneratorCatalog
from .planner import Planner, PlanResult
from .adapter import WorldsmithAdapter, Runbook
from .glb_export import GlbBuilder, glb_summary, read_glb, validate_glb

__version__ = "0.1.0"

__all__ = [
    "Requirement",
    "ImageRef",
    "Choice",
    "Plan",
    "GeneratorCatalogEntry",
    "GENERATORS",
    "GeneratorCatalog",
    "Planner",
    "PlanResult",
    "WorldsmithAdapter",
    "Runbook",
    "GlbBuilder",
    "glb_summary",
    "read_glb",
    "validate_glb",
]
