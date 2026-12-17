import pytest

from scoring import classify_role, create_ai_summary, get_fit_status, keyword_match_score, term_in_text


def test_terms_match_whole_words_only():
    assert term_in_text("ai", "senior ai engineer")
    assert not term_in_text("ai", "maintain the email system")
    assert term_in_text("ehr", "epic ehr integration")
    assert not term_in_text("ml", "html developer")


def test_healthcare_ai_role_scores_high():
    text = "Remote Healthcare AI Product Manager building clinical workflow machine learning tools"

    assert keyword_match_score(text) >= 80


def test_role_without_healthcare_terms_is_capped_at_55():
    # Every non-healthcare category at its maximum: 75 points before the cap.
    text = (
        "Remote anywhere AI machine learning LLM data science python workflow operations "
        "implementation process improvement triage product manager roadmap requirements systems"
    )

    assert keyword_match_score(text) == 55


def test_healthcare_plus_ai_earns_a_bonus():
    assert keyword_match_score("clinical ai") == 8 + 7 + 10


def test_onsite_penalty_is_reduced_for_remote_roles():
    base = 8 + 7 + 10  # clinical + ai + healthcare-and-AI bonus
    assert keyword_match_score("clinical ai") == base
    assert keyword_match_score("clinical ai onsite") == base - 12
    # Remote softens the penalty to at most 8 points.
    assert keyword_match_score("clinical ai remote onsite") == base + 6 - 8


def test_score_never_goes_below_zero_or_above_100():
    assert keyword_match_score("onsite in-office hybrid") == 0

    everything = (
        "healthcare clinical medical hospital patient ehr fhir ai machine learning llm data science "
        "clinical workflow operations implementation product manager roadmap systems remote anywhere"
    )
    assert keyword_match_score(everything) == 100


def test_score_ignores_case_and_extra_whitespace():
    assert keyword_match_score("  CLINICAL \n AI ") == keyword_match_score("clinical ai")


@pytest.mark.parametrize(
    "title, description, category",
    [
        ("Product Manager", "AI clinical platform", "Product"),
        ("Data Analyst", "hospital analytics", "Data / Analytics"),
        ("ML Engineer", "LLM tooling", "AI / ML"),
        ("Implementation Specialist", "rollouts", "Workflow / Operations"),
        ("Registered Nurse", "clinical care", "Healthcare / Clinical Systems"),
        ("Copywriter", "marketing", "General Remote Role"),
    ],
)
def test_classify_role_uses_first_matching_category(title, description, category):
    assert classify_role(title, description) == category


@pytest.mark.parametrize(
    "score, status",
    [(100, "strong fit"), (80, "strong fit"), (79, "good fit"), (60, "good fit"),
     (59, "possible fit"), (40, "possible fit"), (39, "low fit"), (0, "low fit")],
)
def test_fit_status_thresholds(score, status):
    assert get_fit_status(score) == status


def test_summary_names_fit_level_signals_and_category():
    summary = create_ai_summary("Clinical AI Lead", "Acme", "AI / ML", 85, "remote role")

    assert summary.startswith("Strong fit")
    assert "healthcare relevance" in summary
    assert "AI/data alignment" in summary
    assert "remote-work fit" in summary
    assert summary.endswith("Role category: AI / ML.")


def test_summary_falls_back_when_no_signals_match():
    summary = create_ai_summary("Copywriter", "Acme", "General Remote Role", 10, "marketing")

    assert summary.startswith("Low fit")
    assert "general remote role fit" in summary
