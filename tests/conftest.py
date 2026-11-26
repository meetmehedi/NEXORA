"""Shared pytest fixtures for NEXORA."""

import pytest
from django.core.cache import cache
from django.core.management import call_command


@pytest.fixture(autouse=True)
def clear_cache_between_tests():
    """Ensure cache (SiteSettings, rate limits) is clean per test."""
    cache.clear()
    yield
    cache.clear()


@pytest.fixture
def seeded_db(db):
    """Populate database with seed_demo --no-input."""
    call_command("seed_demo", "--no-input")
    return True
