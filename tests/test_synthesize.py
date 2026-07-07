import json
from pathlib import Path

from stages.synthesize import run_synthesize


def _eval(candidate_id: str, score: int) -> dict:
    return {
        "candidate": {
            "candidate_id": candidate_id,
            "name": f"Candidate {candidate_id}",
            "email": f"{candidate_id}@example.com",
            "application_date": "2026-07-01",
            "profile_url": "https://app.ashbyhq.com/candidates/123",
        },
        "overall_score": score,
        "tier": "Tier 1 \u2013 Top",
        "recommendation": "Strong Hire",
        "current_role": "Staff Engineer",
        "prior_role": "Senior Engineer",
        "education": "BS Computer Science",
        "years_experience": "10+ years",
        "key_strengths": "Strong systems work.",
        "key_concerns": "None",
        "culture_fit": "Strong",
        "flags": "None",
        "skills_matrix": {"python": 9},
    }


def test_synthesize_reuses_cached_raw_response_and_appends_overflow(tmp_path: Path):
    data_dir = tmp_path / "data" / "roles" / "demo"
    results_dir = data_dir / "results"
    results_dir.mkdir(parents=True)
    evals_path = results_dir / "stage3_merged_evals.json"
    evals_path.write_text(json.dumps([_eval("c1", 95), _eval("c2", 80), _eval("c3", 70)]))

    raw_response = {
        "candidates": [
            {
                "candidate_id": "c1",
                "name": "Candidate c1",
                "final_rank": 1,
                "final_score": 96,
                "final_tier": "Tier 1 \u2013 Top",
                "ranking_rationale": "Top ranked.",
                "interview_questions": [],
            }
        ]
    }
    (results_dir / "stage4_synthesis_raw.txt").write_text(json.dumps(raw_response))

    out = run_synthesize(
        {
            "today": "2026-07-07",
            "data_dir": data_dir,
            "role": {"title": "Demo Role"},
            "company": {"name": "Acme AI"},
            "synthesis": {"max_candidates": 1, "top_n_for_interview_questions": 1},
        },
        evals_path,
    )

    rows = json.loads(out.read_text())
    assert [r["evaluated"]["candidate"]["candidate_id"] for r in rows] == ["c1", "c2", "c3"]
    assert rows[0]["final_score"] == 96
    assert rows[1]["final_tier"] == "Tier 4 \u2013 Pass"
    assert rows[2]["final_tier"] == "Tier 4 \u2013 Pass"
