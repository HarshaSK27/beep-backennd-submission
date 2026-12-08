from jobfeed.feed import dedupe, load, search


def test_dedupe_strips_tracking_params_and_normalizes_city():
    a = {"company": "Acme Labs", "title": "Data Analyst", "city": "Bangalore", "url": "https://x/1"}
    b = {"company": "Acme Labs", "title": "Data Analyst", "city": "Bengaluru", "url": "https://x/2"}
    c = {"company": "Other Co", "title": "Analyst", "city": "Pune", "url": "https://x/1?utm_source=feed"}
    assert len(dedupe([a, b, c])) == 1


def test_search_filters_and_sorts_newest_first():
    jobs = load("data/jobs.json")
    results = search(jobs, city="Pune", role_contains="analyst", fresher_only=True)
    assert len(results) > 0
    assert all(job["city"] == "Pune" for job in results)
    assert all("analyst" in job["title"].lower() for job in results)
    dates = [job["posted_on"] for job in results]
    assert dates == sorted(dates, reverse=True)


def test_search_city_alias_and_fresher_only_toggle():
    jobs = load("data/jobs.json")
    fresher_bengaluru = search(jobs, city="bangalore", fresher_only=True)
    all_bengaluru = search(jobs, city="Bengaluru", fresher_only=False)
    assert len(fresher_bengaluru) > 0
    assert len(all_bengaluru) >= len(fresher_bengaluru)
    assert all(job["city"] == "Bengaluru" for job in all_bengaluru)


def test_get_jobs_endpoint():
    import pytest

    pytest.importorskip("fastapi")
    pytest.importorskip("httpx")
    from fastapi.testclient import TestClient
    from main import app

    client = TestClient(app)
    resp = client.get("/jobs", params={"city": "Pune", "q": "analyst"})
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, list)
    assert len(data) > 0
    assert all(item["city"] == "Pune" for item in data)
    assert all("analyst" in item["title"].lower() for item in data)
    dates = [item["posted_on"] for item in data]
    assert dates == sorted(dates, reverse=True)

    root_resp = client.get("/")
    assert root_resp.status_code == 200
    assert root_resp.json()["status"] == "ok"
