from datetime import datetime, timedelta, timezone

import pandas as pd
import pytest

from processing import process_jobs, save_outputs


def posted(days):
    return (datetime.now(timezone.utc) - timedelta(days=days, hours=1)).isoformat()


def job(title, description="", days=1, company="Acme", source="Remotive"):
    return {
        "title": title,
        "company": company,
        "source": source,
        "location": "Remote",
        "description": description,
        "posted_date": posted(days) if days is not None else "",
        "url": f"https://example.com/{title.replace(' ', '-')}",
    }


def test_process_jobs_adds_scores_and_freshness():
    [result] = process_jobs([job("Clinical AI Product Manager", "healthcare machine learning workflow", days=2)])

    assert result["fit_score"] >= 80
    assert result["fit_status"] == "strong fit"
    assert result["role_category"] == "Product"
    assert result["posting_age_days"] == 2
    assert result["freshness_status"] == "very fresh"
    assert result["apply_urgency"] == "apply today"
    assert result["ai_summary"].startswith("Strong fit")


def test_process_jobs_tolerates_missing_fields():
    [result] = process_jobs([{}])

    assert result["fit_score"] == 0
    assert result["posting_age_days"] is None
    assert result["apply_urgency"] == "review manually"


@pytest.fixture
def outputs(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    def read(name):
        return pd.read_csv(tmp_path / name)

    return read


def test_save_outputs_writes_every_file_with_the_right_filters(outputs):
    scored = process_jobs([
        job("Clinical AI Product Manager", "healthcare machine learning workflow", days=1, source="Remotive"),
        job("Healthcare Data Analyst", "clinical analytics sql", days=20, source="Jobicy"),
        job("Clinical Operations Lead", "patient workflow", days=None, source="Jobicy"),
        job("Copywriter", "marketing", days=1, source="Himalayas", company="Other"),
        job("Clinical AI Writer", days=1, source="Himalayas", company="Other"),  # scores 31
    ])
    save_outputs(scored)

    all_jobs = outputs("remote_jobs_multisource_scored.csv")
    shortlist = outputs("remote_jobs_multisource_shortlist.csv")
    apply_today = outputs("remote_jobs_apply_today.csv")
    top = outputs("remote_jobs_top_priority.csv")

    assert len(all_jobs) == 5
    assert list(all_jobs["fit_score"]) == sorted(all_jobs["fit_score"], reverse=True)
    assert (shortlist["fit_score"] >= 40).all()
    assert {"Copywriter", "Clinical AI Writer"}.isdisjoint(shortlist["title"])
    assert (apply_today["fit_score"] >= 60).all()
    assert set(apply_today["apply_urgency"]) <= {"apply today", "apply this week", "review manually"}
    assert "Healthcare Data Analyst" not in set(apply_today["title"])  # 20 days old
    assert top["title"].iloc[0] == "Clinical AI Product Manager"  # apply today beats review manually
    assert "urgency_rank" not in top.columns

    sources = outputs("source_count_summary.csv").set_index("source")["job_count"].to_dict()
    assert sources == {"Jobicy": 2, "Remotive": 1, "Himalayas": 2}
    companies = outputs("company_intelligence_summary.csv").set_index("company")["job_count"].to_dict()
    assert companies == {"Acme": 3, "Other": 2}


def test_top_priority_is_limited_to_30(outputs):
    scored = process_jobs([
        job(f"Clinical AI Product Manager {i}", "healthcare machine learning workflow", days=1)
        for i in range(35)
    ])
    save_outputs(scored)

    assert len(outputs("remote_jobs_top_priority.csv")) == 30


def test_top_priority_limit_comes_from_config(outputs, monkeypatch):
    import processing

    monkeypatch.setattr(processing, "TOP_PRIORITY_LIMIT", 5)
    scored = process_jobs([
        job(f"Clinical AI Product Manager {i}", "healthcare machine learning workflow", days=1)
        for i in range(10)
    ])
    save_outputs(scored)

    assert len(outputs("remote_jobs_top_priority.csv")) == 5


def test_save_outputs_writes_nothing_for_no_jobs(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    save_outputs([])

    assert list(tmp_path.iterdir()) == []
