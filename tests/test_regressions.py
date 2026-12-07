import pytest

from jobfeed.feed import dedupe, fresher_feed, min_years, normalize_city


@pytest.mark.parametrize("raw, expected", [
    ("Gurgaon", "Gurugram"),
    ("DELHI", "New Delhi"),
    ("  Navi Mumbai ", "Mumbai"),
    ("NAVI MUMBAI", "Mumbai"),
    ("new delhi", "New Delhi"),
    ("Remote", "Remote"),
])
def test_normalize_city_aliases_any_case_and_whitespace(raw, expected):
    assert normalize_city(raw) == expected


@pytest.mark.parametrize("text, expected", [
    ("0 to 1 year", 0),
    ("0-1 years", 0),
    ("2+ years", 2),
    ("3-5 years", 3),
    ("Freshers welcome", 0),
    ("Internship", 0),
    ("Not specified", None),
])
def test_min_years_boundaries(text, expected):
    assert min_years(text) == expected


def test_dedupe_treats_city_aliases_as_same_city_and_keeps_first():
    a = {"company": "Acme", "title": "Analyst", "city": "Gurgaon", "id": 1}
    b = {"company": "acme", "title": "analyst", "city": "Gurugram", "id": 2}
    c = {"company": "Acme", "title": "Analyst", "city": "Pune", "id": 3}
    assert [j["id"] for j in dedupe([a, b, c])] == [1, 3]


def test_fresher_feed_keeps_low_ranges_and_normalizes_cities():
    jobs = [
        {"company": "A", "title": "Dev", "city": "bangalore", "experience": "0-2 yrs"},
        {"company": "B", "title": "Dev", "city": "Gurgaon", "experience": "1-3 years"},
        {"company": "C", "title": "Dev", "city": "Pune", "experience": "2+ years"},
    ]
    feed = fresher_feed(jobs)
    assert [(j["company"], j["city"]) for j in feed] == [("A", "Bengaluru"), ("B", "Gurugram")]
    assert jobs[0]["city"] == "bangalore"  # input is not mutated


def test_fresher_feed_keeps_fresher_post_listed_after_senior_post_with_same_key():
    senior = {"company": "Acme", "title": "Analyst", "city": "Delhi", "experience": "5+ years"}
    fresher = {"company": "acme", "title": "Analyst", "city": "New Delhi", "experience": "Fresher"}
    assert fresher_feed([senior, fresher]) == [fresher]
