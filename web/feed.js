// Browser port of jobfeed/feed.py. Keep the two in sync; tests/test_frontend_parity.py checks them.

export const CITY_ALIASES = {
  bangalore: "Bengaluru",
  gurgaon: "Gurugram",
  delhi: "New Delhi",
  "navi mumbai": "Mumbai",
};

// Python str.title(): upper-case a letter that follows a non-letter, lower-case the rest.
function titleCase(text) {
  return text
    .toLowerCase()
    .replace(/(^|[^a-z])([a-z])/g, (_, before, letter) => before + letter.toUpperCase());
}

export function normalizeCity(city) {
  const c = city.trim();
  return CITY_ALIASES[c.toLowerCase()] ?? titleCase(c);
}

export function minYears(experience) {
  const e = experience.toLowerCase();
  if (e.includes("fresher") || e.includes("intern")) return 0;
  const nums = e.match(/\d+/g);
  return nums ? Math.min(...nums.map(Number)) : null;
}

export function isFresher(job) {
  const y = minYears(job.experience);
  return y !== null && y <= 1;
}

export function dedupe(jobs) {
  const seen = new Set();
  return jobs.filter((j) => {
    const key = JSON.stringify([
      j.company.trim().toLowerCase(),
      j.title.trim().toLowerCase(),
      normalizeCity(j.city).toLowerCase(),
    ]);
    if (seen.has(key)) return false;
    seen.add(key);
    return true;
  });
}

export function fresherFeed(jobs) {
  return dedupe(jobs.filter(isFresher)).map((j) => ({ ...j, city: normalizeCity(j.city) }));
}

export function newestFirst(jobs) {
  return [...jobs].sort((a, b) => (a.posted_on < b.posted_on ? 1 : a.posted_on > b.posted_on ? -1 : 0));
}

// Same filters as search() in feed.py; `jobs` is an already cleaned feed.
export function filterJobs(jobs, city, roleContains) {
  const wanted = city && city.trim() ? normalizeCity(city).toLowerCase() : null;
  const needle = roleContains && roleContains.trim() ? roleContains.trim().toLowerCase() : null;
  return jobs.filter(
    (j) => (!wanted || j.city.toLowerCase() === wanted) && (!needle || j.title.toLowerCase().includes(needle)),
  );
}
