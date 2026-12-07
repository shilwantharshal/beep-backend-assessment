"""web/feed.js must clean and filter jobs exactly like jobfeed/feed.py."""
import json
import shutil
import subprocess
from pathlib import Path

import pytest

from jobfeed.feed import fresher_feed, load, min_years, normalize_city, search
from jobfeed.server import DATA_PATH

FEED_JS = Path(__file__).resolve().parent.parent / "web" / "feed.js"
NODE = shutil.which("node")

SEARCHES = [[None, None], ["Pune", "analyst"], ["bangalore", None], ["GURGAON", "DEV"],
            [None, "  engineer "], ["  navi mumbai ", None], ["Atlantis", None]]
CITIES = ["bangalore", " NAVI MUMBAI ", "new delhi", "o'hara", "san-jose", "3rd city", "Remote"]
EXPERIENCES = ["0-2 yrs", "1-3 years", "5+ years", "10-12 years", "Freshers welcome",
               "Internship", "0 to 1 year", "Not specified"]

NODE_SCRIPT = """
const fs = require("fs");
const [feedPath, dataPath, inputs] = process.argv.slice(1);
const source = "data:text/javascript," + encodeURIComponent(fs.readFileSync(feedPath, "utf8"));
import(source).then((m) => {
  const jobs = JSON.parse(fs.readFileSync(dataPath, "utf8"));
  const { searches, cities, experiences } = JSON.parse(inputs);
  const feed = m.newestFirst(m.fresherFeed(jobs));
  process.stdout.write(JSON.stringify({
    fresher: m.fresherFeed(jobs),
    searches: searches.map(([city, q]) => m.filterJobs(feed, city, q)),
    cities: cities.map(m.normalizeCity),
    experiences: experiences.map(m.minYears),
  }));
});
"""


@pytest.fixture(scope="module")
def js():
    if NODE is None:
        pytest.skip("node is not installed")
    inputs = json.dumps({"searches": SEARCHES, "cities": CITIES, "experiences": EXPERIENCES})
    done = subprocess.run([NODE, "-e", NODE_SCRIPT, str(FEED_JS), str(DATA_PATH), inputs],
                          capture_output=True, text=True, timeout=30, check=True)
    return json.loads(done.stdout)


def test_fresher_feed_matches_backend(js):
    assert js["fresher"] == fresher_feed(load(DATA_PATH))


def test_filters_and_sorting_match_backend_search(js):
    jobs = load(DATA_PATH)
    assert js["searches"] == [search(jobs, city, q) for city, q in SEARCHES]


def test_normalization_and_experience_parsing_match_backend(js):
    assert js["cities"] == [normalize_city(c) for c in CITIES]
    assert js["experiences"] == [min_years(e) for e in EXPERIENCES]
