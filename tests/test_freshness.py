from datetime import datetime, timedelta, timezone

import pytest

from freshness import calculate_posting_age_days, get_apply_urgency, get_freshness_status


def days_ago(days, hours=1):
    return datetime.now(timezone.utc) - timedelta(days=days, hours=hours)


def test_iso_date_with_z_suffix():
    posted = days_ago(5).strftime("%Y-%m-%dT%H:%M:%SZ")

    assert calculate_posting_age_days(posted) == 5


def test_iso_date_with_offset():
    assert calculate_posting_age_days(days_ago(2).isoformat()) == 2


def test_rfc_2822_date_from_rss_style_feeds():
    posted = days_ago(10).strftime("%a, %d %b %Y %H:%M:%S +0000")

    assert calculate_posting_age_days(posted) == 10


def test_naive_date_is_treated_as_utc():
    posted = days_ago(4).replace(tzinfo=None).isoformat()

    assert calculate_posting_age_days(posted) == 4


def test_future_date_counts_as_zero_days():
    future = (datetime.now(timezone.utc) + timedelta(days=3)).isoformat()

    assert calculate_posting_age_days(future) == 0


@pytest.mark.parametrize("value", [None, "", "not a date", "2026-13-45"])
def test_missing_or_invalid_dates_give_none(value):
    assert calculate_posting_age_days(value) is None


@pytest.mark.parametrize(
    "age, status, urgency",
    [
        (None, "unknown", "review manually"),
        (0, "very fresh", "apply today"),
        (3, "very fresh", "apply today"),
        (4, "fresh", "apply this week"),
        (7, "fresh", "apply this week"),
        (8, "aging", "apply soon"),
        (14, "aging", "apply soon"),
        (15, "probably stale", "low priority"),
    ],
)
def test_freshness_and_urgency_thresholds(age, status, urgency):
    assert get_freshness_status(age) == status
    assert get_apply_urgency(age) == urgency
