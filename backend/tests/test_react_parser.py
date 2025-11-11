import importlib.util
import os
import pytest


# Load refactor_engine module directly to avoid importing top-level package
HERE = os.path.dirname(__file__)
REF_ENGINE_PATH = os.path.abspath(os.path.join(HERE, "..", "app", "services", "refactor_engine.py"))
spec = importlib.util.spec_from_file_location("refactor_engine", REF_ENGINE_PATH)
refactor_engine = importlib.util.module_from_spec(spec)
spec.loader.exec_module(refactor_engine)


class DummyClaude:
    pass


class DummyRag:
    pass


@pytest.fixture
def parser():
    return refactor_engine.ReActRefactorer(claude_service=DummyClaude(), rag_service=DummyRag())


def test_parse_labelled_sections(parser):
    text = """
THOUGHT: Consider retrieving examples
ACTION: RETRIEVE
DETAILS: search for 'caching patterns' and 'memoization'
"""
    parsed = parser._parse_plan_text(text)
    assert parsed["action"] == "RETRIEVE"
    assert "caching" in parsed["details"]


def test_parse_embedded_json(parser):
    text = 'Here is a plan:\n{"thought": "use patterns", "action": "refactor", "details": "apply naming"}\nend'
    parsed = parser._parse_plan_text(text)
    assert parsed["action"] == "REFACTOR"
    assert "naming" in parsed["details"].lower()


def test_parse_messy_fallback(parser):
    text = "I think we should refactor this code now to improve readability and clarity."
    parsed = parser._parse_plan_text(text)
    assert parsed["action"] == "REFACTOR"


def test_parse_retrieve_keyword(parser):
    text = "We should look up similar implementations and search for best practices."
    parsed = parser._parse_plan_text(text)
    assert parsed["action"] == "RETRIEVE"
