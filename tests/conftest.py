"""Fixtures shared by the tests."""

import pytest


@pytest.fixture
def sleeps(monkeypatch) -> list[float]:
    """Record the requested sleeps instead of waiting."""
    requested: list[float] = []
    monkeypatch.setattr("time.sleep", requested.append)
    return requested
