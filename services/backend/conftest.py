"""
Pytest configuration for Noesis backend.

Excludes standalone integration scripts that are meant to be run directly
(not as part of the automated pytest suite), and makes sure no test can spend
money.
"""

import os

import pytest

# The suite mocks every LLM call. Replace any real key before app code reads it,
# so a call that slips past a mock is rejected by the API instead of billed.
os.environ["OPENAI_API_KEY"] = "test-key-not-real"

collect_ignore = [
    "tests/test_rag_optimization.py",  # Standalone integration script — requires live DB + project_id
]


@pytest.fixture(autouse=True)
def _neutral_guard_env(monkeypatch):
    """Clear the LLM guardrail variables so mocked tests ignore the ambient shell.

    The guardrail is checked before the (mocked) call, so running the suite with
    NOESIS_LLM_KILL_SWITCH=1 exported would fail tests that spend nothing. Tests
    that assert the guardrails DO fire set the variables themselves.
    """
    for name in ("NOESIS_LLM_KILL_SWITCH", "EVAL_REPLAY_ONLY",
                 "NOESIS_LLM_MAX_SPEND_USD", "NOESIS_LLM_MAX_CALLS"):
        monkeypatch.delenv(name, raising=False)
