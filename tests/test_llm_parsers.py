import pytest

from stages.deep_eval import _parse_eval_response
from stages.synthesize import _parse_synthesis_response
from stages.triage import _parse_triage_response


def test_triage_parser_extracts_json_from_markdown_fence():
    parsed = _parse_triage_response(
        '```json\n{"score": 4, "rationale": "Strong signal", "pass": true}\n```'
    )

    assert parsed == {"score": 4, "rationale": "Strong signal", "pass": True}


def test_eval_parser_fills_missing_fields_and_clamps_scores():
    parsed = _parse_eval_response(
        '{"overall_score": 120, "skills_matrix": {"python": 99}}',
        ["python", "postgres"],
    )

    assert parsed["overall_score"] == 100
    assert parsed["skills_matrix"] == {"python": 10, "postgres": 1}
    assert parsed["recommendation"] == "N/A"


def test_model_parsers_raise_on_unparseable_text():
    with pytest.raises(ValueError):
        _parse_triage_response("not json")
    with pytest.raises(ValueError):
        _parse_eval_response("not json", ["python"])
    with pytest.raises(ValueError):
        _parse_synthesis_response("not json")
