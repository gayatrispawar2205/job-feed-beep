"""Extra tests for the fixes and the search track. The original tests/test_feed.py is unchanged."""
from jobfeed.feed import load, dedupe, fresher_feed, is_fresher, min_years, normalize_city, search
from jobfeed.api import jobs_response

JOBS = load()


def test_min_years_edge_cases():
    assert min_years("Fresher") == 0
    assert min_years("Freshers welcome") == 0
    assert min_years("Internship") == 0
    assert min_years("0 to 1 year") == 0
    assert min_years("2+ years") == 2
    assert min_years("not specified") is None


def test_city_aliases_all_cases_and_spaces():
    assert normalize_city("  navi   MUMBAI ") == "Mumbai"
    assert normalize_city("GURGAON") == "Gurugram"
    assert normalize_city("delhi") == "New Delhi"
    assert normalize_city("new delhi") == "New Delhi"


def test_dedupe_keeps_different_posts_with_same_company_title_city():
    # J001 and J271: same company/title/city but different links, dates and experience.
    a = {"company": "Quanta AI", "title": "Frontend Developer", "city": "bangalore", "url": "https://jobs.example.com/1"}
    b = {"company": "Quanta AI", "title": "Frontend Developer", "city": "Bengaluru", "url": "https://jobs.example.com/271"}
    assert len(dedupe([a, b])) == 2


def test_dedupe_alias_city_counts_as_same():
    a = {"company": "A", "title": "T", "city": "Gurgaon", "url": "https://x/1"}
    b = {"company": "a", "title": "t", "city": "gurugram", "url": "https://x/1?utm_medium=x"}
    assert len(dedupe([a, b])) == 1


def test_dataset_counts():
    assert len(JOBS) == 325
    assert len(dedupe(JOBS)) == 300                 # J301-J325 are utm_source copies
    feed = fresher_feed(JOBS)
    assert len(feed) == 206 and all(is_fresher(j) for j in feed)
    assert {j["city"] for j in feed} == {"Bengaluru", "Gurugram", "Hyderabad", "Mumbai", "New Delhi", "Pune", "Remote"}


def test_search_filters_and_sorts_newest_first():
    res = search(JOBS, city="bangalore", role_contains="DEVELOPER")
    assert res and all(j["city"] == "Bengaluru" and "developer" in j["title"].lower() and is_fresher(j) for j in res)
    dates = [j["posted_on"] for j in search(JOBS)]
    assert dates == sorted(dates, reverse=True)


def test_search_defaults_and_fresher_flag():
    assert {j["id"] for j in search(JOBS)} == {j["id"] for j in fresher_feed(JOBS)}
    assert len(search(JOBS, fresher_only=False)) == 300
    assert search(JOBS, city="  ", role_contains="") == search(JOBS)
    assert search(JOBS, city="Atlantis") == []


def test_search_does_not_mutate_input():
    raw = [dict(j) for j in JOBS[:5]]
    search(raw, city="pune")
    assert raw == JOBS[:5]


def test_http_endpoint():
    status, body = jobs_response("city=Pune&q=analyst")
    assert status == 200 and body["count"] == len(body["jobs"]) == len(search(JOBS, city="Pune", role_contains="analyst"))
    assert jobs_response("fresher=false")[1]["count"] == 300
    assert jobs_response("fresher=maybe")[0] == 400
