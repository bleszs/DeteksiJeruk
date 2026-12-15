"""Default test configuration must never use real cloud sender credentials."""
import pytest


@pytest.fixture(autouse=True)
def isolated_default_environment(monkeypatch):
    monkeypatch.setenv('BLYNK_AUTH_TOKEN','')
    monkeypatch.setenv('JERUK_MODE','local')
    monkeypatch.setenv('DATABASE_URL','')
    monkeypatch.setenv('JERUK_DATABASE_SCHEMA','jeruk')
    monkeypatch.setenv('SUPABASE_URL','')
    monkeypatch.setenv('SUPABASE_SERVICE_ROLE_KEY','')
