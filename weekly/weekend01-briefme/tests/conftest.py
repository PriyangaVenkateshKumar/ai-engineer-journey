"""Shared test setup: force DRY_RUN so no test ever calls the paid API."""

import pytest


@pytest.fixture(autouse=True)
def dry_run(monkeypatch):
    monkeypatch.setenv("BRIEFME_DRY_RUN", "1")
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
