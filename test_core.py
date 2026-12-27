import json
from unittest.mock import patch

import pytest

from agent import core


def test_fallback_queries_are_bounded():
    result = core.fallback_queries("climate adaptation", "policy tradeoffs", 3)
    assert len(result) == 3
    assert result[0] == "climate adaptation"


def test_sources_are_deduplicated_and_numbered():
    a = core.Source("Title A", "https://example.com/a", "A", "Web", "q")
    duplicate = core.Source("Title B", "https://example.com/a", "B", "Wikipedia", "q")
    b = core.Source("Title C", "https://example.com/b", "C", "Crossref", "q")
    with patch.object(core, "search_web", return_value=[a]), \
         patch.object(core, "search_wikipedia", return_value=[duplicate]), \
         patch.object(core, "search_crossref", return_value=[b]):
        sources, warnings = core.collect_sources(["q"])
    assert len(sources) == 2
    assert [x.id for x in sources] == ["S1", "S2"]
    assert not warnings


def test_one_provider_fails_without_stopping_the_rest():
    source = core.Source("Research", "https://doi.org/10.1000/test", "Test", "Crossref", "q")
    with patch.object(core, "search_web", side_effect=RuntimeError("blocked")), \
         patch.object(core, "search_wikipedia", return_value=[]), \
         patch.object(core, "search_crossref", return_value=[source]):
        sources, warnings = core.collect_sources(["q"])
    assert len(sources) == 1
    assert "Web search unavailable" in warnings[0]


def test_no_evidence_does_not_call_synthesis():
    with patch.object(core, "plan_queries", return_value=["x"]), \
         patch.object(core, "collect_sources", return_value=([], [])), \
         patch.object(core, "gemini_text") as gemini:
        result = core.run_research("Topic", "Overview", "test-key")
    assert "No sources were retrieved" in result.report
    gemini.assert_not_called()


def test_successful_report_json_export():
    s = core.Source("One", "https://example.org", "Excerpt", "Web", "q", "S1")
    with patch.object(core, "plan_queries", return_value=["q"]), \
         patch.object(core, "collect_sources", return_value=([s], [])), \
         patch.object(core, "gemini_text", return_value="# Summary\nClaim [S1]"):
        result = core.run_research("Topic", "Overview", "test-key")
    assert "[S1]" in result.report
    assert json.loads(result.as_json())["sources"][0]["id"] == "S1"


def test_invalid_inputs():
    with pytest.raises(ValueError):
        core.run_research("ab", "Overview", "key")
    with pytest.raises(ValueError):
        core.run_research("Topic", "Overview", "")


def test_url_validation_rejects_non_https():
    assert core.valid_url("https://example.com/path")
    assert not core.valid_url("javascript:alert(1)")
    assert not core.valid_url("http://localhost/")


def test_gemini_planning_falls_back_on_bad_json():
    with patch.object(core, "gemini_text", return_value="invalid"):
        result = core.plan_queries("Topic", "Goal", 3, "key", "model")
    assert result == core.fallback_queries("Topic", "Goal", 3)
