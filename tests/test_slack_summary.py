import json
from pathlib import Path

from stages.slack_summary import generate_combined_slack_summary, generate_slack_summary


def _synth_candidate(candidate_id: str, name: str, score: int) -> dict:
    return {
        "evaluated": {
            "candidate": {
                "candidate_id": candidate_id,
                "name": name,
                "email": f"{candidate_id}@example.com",
                "application_date": "2026-07-01",
                "profile_url": "https://app.ashbyhq.com/candidates/123",
            },
            "recommendation": "Strong Hire",
            "current_role": "Staff Engineer",
            "key_strengths": "Strong backend ownership. Clear architecture depth.",
        },
        "final_rank": 1,
        "final_score": score,
        "final_tier": "Tier 1 \u2013 Top",
    }


def test_single_role_slack_summary_writes_under_role_data_dir(tmp_path: Path):
    data_dir = tmp_path / "data" / "roles" / "staff-backend-engineer"
    synth_path = data_dir / "results" / "stage4_synthesis.json"
    report_path = data_dir / "reports" / "report.html"
    synth_path.parent.mkdir(parents=True)
    report_path.parent.mkdir(parents=True)
    synth_path.write_text(json.dumps([_synth_candidate("c1", "Jane Doe", 91)]))
    report_path.write_text("<html></html>")

    out = generate_slack_summary(
        synth_path,
        report_path,
        {
            "today": "2026-07-07",
            "data_dir": data_dir,
            "role": {"title": "Staff Backend Engineer"},
            "report": {"min_score": 80},
        },
    )

    assert out == data_dir / "results" / "slack_summary.json"
    summary = json.loads(out.read_text())
    assert summary["total_qualified"] == 1
    assert "Jane Doe" in summary["message"]
    assert summary["report_path"] == str(report_path.resolve())


def test_combined_slack_summary_writes_combined_path(tmp_path: Path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    synth_path = tmp_path / "role-a.json"
    report_path = tmp_path / "combined.html"
    synth_path.write_text(json.dumps([_synth_candidate("c1", "Jane Doe", 91)]))
    report_path.write_text("<html></html>")

    out = generate_combined_slack_summary(
        [({"company": {"name": "Acme AI"}, "role": {"title": "Staff Backend Engineer"}}, synth_path)],
        report_path,
    )

    assert out == Path("data") / "results" / "slack_summary.json"
    summary = json.loads(out.read_text())
    assert summary["roles"] == 1
    assert summary["total_qualified"] == 1
    assert "Staff Backend Engineer" in summary["message"]
