from text_utils import clean_text, dedupe_jobs, extract_job_list, html_to_text, list_item_to_text


def test_clean_text_collapses_whitespace():
    assert clean_text("  Senior \n\t Data   Analyst ") == "Senior Data Analyst"


def test_clean_text_handles_empty_and_non_strings():
    assert clean_text(None) == ""
    assert clean_text("") == ""
    assert clean_text(42) == "42"


def test_html_to_text_strips_tags_and_keeps_word_breaks():
    assert html_to_text("<p>Build <b>clinical</b> tools</p><ul><li>FHIR</li></ul>") == "Build clinical tools FHIR"
    assert html_to_text(None) == ""


def test_list_item_to_text_reads_name_label_or_title():
    assert list_item_to_text({"name": " Kenya "}) == "Kenya"
    assert list_item_to_text({"label": "EMEA"}) == "EMEA"
    assert list_item_to_text({"title": "UTC+3"}) == "UTC+3"
    assert list_item_to_text({}) == ""
    assert list_item_to_text("Worldwide") == "Worldwide"


def test_dedupe_ignores_case_and_punctuation_and_keeps_first():
    first = {"title": "Data Analyst", "company": "Acme Health", "url": "https://x.io/1", "source": "A"}
    duplicate = {"title": "data analyst!", "company": "ACME  health", "url": "https://x.io/1", "source": "B"}
    other = {"title": "Data Analyst", "company": "Acme Health", "url": "https://x.io/2"}

    assert dedupe_jobs([first, duplicate, other]) == [first, other]


def test_extract_job_list_accepts_common_response_shapes():
    jobs = [{"title": "A"}]

    assert extract_job_list(jobs) == jobs
    assert extract_job_list({"jobs": jobs}) == jobs
    assert extract_job_list({"data": jobs}) == jobs
    assert extract_job_list({"results": jobs}) == jobs
    assert extract_job_list({"jobs": "not a list"}) == []
    assert extract_job_list("unexpected") == []
