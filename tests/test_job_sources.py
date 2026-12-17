"""Each job-board adapter, fed fake responses instead of real HTTP calls."""

import pytest
import requests

import job_sources

FIELDS = {"title", "company", "source", "location", "description", "posted_date", "url"}


class FakeResponse:
    def __init__(self, payload=None, text=""):
        self._payload = payload
        self.text = text

    def json(self):
        return self._payload


@pytest.fixture
def fake_fetch(monkeypatch):
    """Route fetch() to canned responses; record the calls."""
    calls = []
    responses = {}

    def fetch(url, **kwargs):
        calls.append((url, kwargs))
        result = responses.get(url)
        if isinstance(result, Exception):
            raise result
        if callable(result):
            return result(url, **kwargs)
        return result

    monkeypatch.setattr(job_sources, "fetch", fetch)
    return SimpleRouter(responses, calls)


class SimpleRouter:
    def __init__(self, responses, calls):
        self.responses = responses
        self.calls = calls

    def on(self, url, response):
        self.responses[url] = response


def test_remoteok_skips_the_status_row(fake_fetch):
    fake_fetch.on("https://remoteok.com/api", FakeResponse([
        {"legal": "status row"},
        {"position": " Clinical  AI Engineer ", "company": "Acme", "location": "Worldwide",
         "description": "Build things", "date": "2026-12-01T00:00:00+00:00", "url": "https://remoteok.com/1"},
    ]))

    [job] = job_sources.scrape_remoteok()

    assert set(job) == FIELDS
    assert job["title"] == "Clinical AI Engineer"
    assert job["source"] == "Remote OK"


def test_remotive_maps_its_field_names(fake_fetch):
    fake_fetch.on("https://remotive.com/api/remote-jobs", FakeResponse({"jobs": [
        {"title": "Data Analyst", "company_name": "MedCo", "candidate_required_location": "Africa",
         "description": "SQL", "publication_date": "2026-12-01", "url": "https://remotive.com/1"},
    ]}))

    [job] = job_sources.scrape_remotive()

    assert job["company"] == "MedCo"
    assert job["location"] == "Africa"
    assert job["posted_date"] == "2026-12-01"


def test_weworkremotely_parses_job_listings_and_dedupes(fake_fetch):
    html = """
    <section class="jobs"><ul>
      <li><a href="/jobs/1"><span>Acme Health</span><span>Product Manager</span><span>Anywhere</span></a></li>
      <li><a href="/jobs/2"><span>Beta</span><span>Analyst</span></a></li>
      <li><span>No link, skipped</span></li>
      <li class="view-all"><a href="/all">View all</a></li>
    </ul></section>
    """
    for url in [
        "https://weworkremotely.com/categories/remote-programming-jobs",
        "https://weworkremotely.com/categories/remote-product-jobs",
        "https://weworkremotely.com/categories/remote-design-jobs",
        "https://weworkremotely.com/categories/remote-customer-support-jobs",
        "https://weworkremotely.com/categories/remote-sales-and-marketing-jobs",
        "https://weworkremotely.com/categories/remote-business-and-management-jobs",
    ]:
        fake_fetch.on(url, FakeResponse(text=html))

    jobs = job_sources.scrape_weworkremotely()

    assert len(jobs) == 2  # same two jobs on every category page, deduped
    first, second = jobs
    assert (first["company"], first["title"], first["location"]) == ("Acme Health", "Product Manager", "Anywhere")
    assert first["url"] == "https://weworkremotely.com/jobs/1"
    assert second["location"] == "Remote"  # fewer than three spans


def test_himalayas_joins_locations_and_skips_incomplete_items(fake_fetch):
    fake_fetch.on("https://himalayas.app/jobs/api/search", FakeResponse({"jobs": [
        {"title": "Clinical Data Scientist", "companyName": "Acme",
         "locationRestrictions": [{"name": "Kenya"}, "Nigeria"], "timezoneRestriction": [{"label": "UTC+3"}],
         "description": "<p>Use <b>FHIR</b></p>", "pubDate": "2026-12-01", "applicationLink": "https://apply/1"},
        {"title": "No company", "companyName": ""},
        {"title": "Remote anywhere", "companyName": "Beta", "excerpt": "Short", "url": "https://h/2"},
    ]}))

    jobs = job_sources.scrape_himalayas()

    assert len(jobs) == 2  # one result set per search term, deduped
    first, second = jobs
    assert first["location"] == "Kenya, Nigeria, UTC+3"
    assert first["description"] == "Use FHIR"
    assert first["url"] == "https://apply/1"
    assert second["location"] == "Remote"
    assert second["description"] == "Short"
    assert len(fake_fetch.calls) == len(job_sources.SOURCE_SEARCH_TERMS)


def test_jobicy_maps_fields_and_defaults_location(fake_fetch):
    fake_fetch.on("https://jobicy.com/api/v2/remote-jobs", FakeResponse({"jobs": [
        {"jobTitle": "Healthcare Analyst", "companyName": "Acme", "jobGeo": "",
         "jobExcerpt": "<i>Claims</i> data", "pubDate": "2026-12-01", "url": "https://jobicy.com/1"},
    ]}))

    [job] = job_sources.scrape_jobicy()

    assert job["location"] == "Remote"
    assert job["description"] == "Claims data"
    assert len(fake_fetch.calls) == 4


def test_remotejobs_org_reads_nested_company(fake_fetch):
    fake_fetch.on("https://remotejobs.org/api/v1/jobs", FakeResponse({"data": [
        {"title": "Product Owner", "company": {"name": "MedCo"}, "location": "",
         "description": "<p>EHR</p>", "posted_at": "2026-12-01", "url": "https://r/1"},
        {"title": "No company", "company": None},
    ]}))

    [job] = job_sources.scrape_remotejobs_org()

    assert job["company"] == "MedCo"
    assert job["location"] == "Remote"
    assert job["url"] == "https://r/1"


def test_single_source_failure_returns_empty_list(fake_fetch):
    fake_fetch.on("https://remoteok.com/api", requests.ConnectionError("down"))
    fake_fetch.on("https://remotive.com/api/remote-jobs", requests.HTTPError("503"))

    assert job_sources.scrape_remoteok() == []
    assert job_sources.scrape_remotive() == []


def test_one_failed_search_term_does_not_stop_the_others(fake_fetch):
    def by_term(url, params):
        if params["q"] == job_sources.SOURCE_SEARCH_TERMS[0]:
            raise requests.Timeout("slow")
        return FakeResponse({"jobs": [
            {"title": f"Analyst {params['q']}", "companyName": "Acme"},
        ]})

    fake_fetch.on("https://himalayas.app/jobs/api/search", by_term)

    jobs = job_sources.scrape_himalayas()

    assert len(jobs) == len(job_sources.SOURCE_SEARCH_TERMS) - 1
