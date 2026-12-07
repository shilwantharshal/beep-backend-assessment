import json
import threading
from http.server import ThreadingHTTPServer
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import pytest

from jobfeed.feed import load, search
from jobfeed.server import DATA_PATH, make_handler

JOBS = [
    {"id": "1", "title": "Data Analyst", "company": "Acme", "city": "pune",
     "experience": "Fresher", "posted_on": "2026-11-02"},
    {"id": "2", "title": "Business Analyst", "company": "Beta", "city": "Bangalore",
     "experience": "0-2 yrs", "posted_on": "2026-11-05"},
    {"id": "3", "title": "Senior Analyst", "company": "Gamma", "city": "Pune",
     "experience": "5+ years", "posted_on": "2026-11-09"},
    {"id": "4", "title": "Backend Engineer", "company": "Delta", "city": "PUNE",
     "experience": "1-3 years", "posted_on": "2026-11-07"},
    {"id": "5", "title": "DATA ANALYST", "company": "acme", "city": "Pune",
     "experience": "Fresher", "posted_on": "2026-11-01"},
]


def ids(jobs):
    return [j["id"] for j in jobs]


# search()

def test_search_defaults_to_deduped_fresher_feed_newest_first():
    assert ids(search(JOBS)) == ["4", "2", "1"]


def test_search_city_only_matches_aliases_and_any_case():
    assert ids(search(JOBS, city="bengaluru")) == ["2"]
    assert ids(search(JOBS, city="BANGALORE")) == ["2"]
    assert ids(search(JOBS, city=" pune ")) == ["4", "1"]


def test_search_role_only_is_case_insensitive_substring():
    assert ids(search(JOBS, role_contains="ANALYST")) == ["2", "1"]


def test_search_combined_filters():
    assert ids(search(JOBS, city="Pune", role_contains="analyst")) == ["1"]


def test_search_without_fresher_filter_includes_experienced_posts():
    assert ids(search(JOBS, city="Pune", role_contains="analyst", fresher_only=False)) == ["3", "1"]


@pytest.mark.parametrize("blank", [None, "", "   "])
def test_search_blank_filters_are_ignored(blank):
    assert ids(search(JOBS, city=blank, role_contains=blank)) == ["4", "2", "1"]


def test_search_no_match_and_empty_input_return_empty_list():
    assert search(JOBS, city="Atlantis") == []
    assert search([]) == []


def test_search_does_not_mutate_input():
    snapshot = json.dumps(JOBS)
    search(JOBS, city="Bengaluru")
    assert json.dumps(JOBS) == snapshot


def test_search_on_real_data_is_sorted_and_filtered():
    results = search(load(DATA_PATH), city="Pune", role_contains="analyst")
    assert results
    dates = [j["posted_on"] for j in results]
    assert dates == sorted(dates, reverse=True)
    assert all(j["city"] == "Pune" and "analyst" in j["title"].lower() for j in results)


# GET /jobs

@pytest.fixture
def serve():
    servers = []

    def start(jobs=JOBS):
        server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(jobs))
        threading.Thread(
            target=server.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True
        ).start()
        servers.append(server)
        return f"http://127.0.0.1:{server.server_address[1]}"

    yield start
    for server in servers:
        server.shutdown()
        server.server_close()


def call(url, method="GET"):
    try:
        with urlopen(Request(url, method=method), timeout=5) as resp:
            return resp.status, resp.headers, json.loads(resp.read())
    except HTTPError as err:
        return err.code, err.headers, json.loads(err.read())


def test_get_jobs_filters_fresher_posts_by_city_and_role(serve):
    status, headers, body = call(serve() + "/jobs?city=Pune&q=analyst")
    assert status == 200
    assert headers["Content-Type"].startswith("application/json")
    assert ids(body) == ["1"]


def test_get_jobs_without_params_returns_fresher_feed(serve):
    status, _, body = call(serve() + "/jobs")
    assert (status, ids(body)) == (200, ["4", "2", "1"])


def test_get_jobs_empty_result_is_200_with_empty_list(serve):
    status, _, body = call(serve() + "/jobs?city=Atlantis")
    assert (status, body) == (200, [])


def test_get_jobs_decodes_url_encoded_values_and_ignores_unknown_params(serve):
    status, _, body = call(serve() + "/jobs?q=data%20analyst&_=123")
    assert (status, ids(body)) == (200, ["1"])


@pytest.mark.parametrize("query", ["city=Pune&city=Mumbai", "q=a&q=b"])
def test_get_jobs_rejects_repeated_params_with_400(serve, query):
    status, _, body = call(serve() + "/jobs?" + query)
    assert status == 400
    assert body["error"]


def test_unknown_path_is_404(serve):
    assert call(serve() + "/nope")[0] == 404


def test_non_get_method_is_405_with_allow_header(serve):
    status, headers, _ = call(serve() + "/jobs", method="POST")
    assert status == 405
    assert headers["Allow"] == "GET"


def test_runtime_failure_is_logged_and_returns_generic_500(serve, caplog):
    broken = [{"id": "x", "title": "Analyst", "company": "A", "city": "Pune"}]  # no "experience"
    status, _, body = call(serve(broken) + "/jobs")
    assert status == 500
    assert body == {"error": "Internal server error"}
    assert "search failed" in caplog.text
