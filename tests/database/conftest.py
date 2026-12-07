"""Skip database tests that need raw captures kept outside the repository.

The frozen Phase 2 and Phase 4 replay inputs are stored outside the repository
(see the README's reproducibility limits). A fresh clone cannot replay them, so
these tests skip there. Set PULSE_REQUIRE_DB_TESTS=1 to fail instead of skip.
"""

from __future__ import annotations

import json
import os

import pytest
from dotenv import dotenv_values

from pulse.phase2_postgres.manifest import MANIFEST, ROOT

_NEEDS_FROZEN_ROOTS = {"test_frozen_phase2_loader.py", "test_phase4_replay_db.py"}


def _missing_roots() -> list[str]:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    dotenv = dotenv_values(ROOT / ".env")
    return [
        name
        for name in manifest["root_environment"].values()
        if not (os.environ.get(name) or dotenv.get(name))
    ]


@pytest.fixture(autouse=True)
def _require_external_frozen_roots(request: pytest.FixtureRequest) -> None:
    if request.path.name not in _NEEDS_FROZEN_ROOTS:
        return
    missing = _missing_roots()
    if missing and os.environ.get("PULSE_REQUIRE_DB_TESTS") != "1":
        pytest.skip(f"external frozen roots not configured: {', '.join(missing)}")
