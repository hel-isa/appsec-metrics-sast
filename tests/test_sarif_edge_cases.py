from src.app.metrics.sarif_metrics import compute_metrics
from src.app.metrics.severity import band_from_level, normalize_severity


def _doc(results, rules=None, tool="Scanner"):
    return {"runs": [{"tool": {"driver": {"name": tool, "rules": rules or []}}, "results": results}]}


def test_result_score_overrides_rule_score():
    rules = [{"id": "r1", "properties": {"security-severity": "3.0"}}]
    results = [{"ruleId": "r1", "properties": {"security-severity": "9.5"}}]
    m = compute_metrics([_doc(results, rules)])
    assert m["by_severity"]["critical"] == 1
    assert m["by_severity"]["low"] == 0


def test_rule_score_used_when_result_has_none():
    rules = [{"id": "r1", "properties": {"security-severity": "7.2"}, "shortDescription": {"text": "Bad"}}]
    m = compute_metrics([_doc([{"ruleId": "r1", "level": "note"}], rules)])
    assert m["by_severity"]["high"] == 1
    assert m["top_rules"][0]["description"] == "Bad"


def test_invalid_score_falls_back_to_level():
    assert normalize_severity("not-a-number", "error") == "high"
    assert band_from_level(None) == "low"
    assert band_from_level("NONE") == "none"


def test_missing_locations_and_rule_id_are_counted():
    m = compute_metrics([_doc([{}])])
    assert m["summary"]["total_findings"] == 1
    assert m["top_files"][0]["file"] == "(unknown)"
    assert m["top_rules"][0]["rule_id"] == "(no-rule-id)"


def test_top_n_limits_output():
    results = [{"ruleId": f"r{i}"} for i in range(5)]
    m = compute_metrics([_doc(results)], top_n=2)
    assert len(m["top_rules"]) == 2
    assert m["summary"]["unique_rules"] == 5
