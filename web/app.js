import { fresherFeed, newestFirst, filterJobs } from "./feed.js";

const DATA_URL = "data/jobs.json"; // relative to the page, so it works under any base path
const REQUIRED_FIELDS = ["title", "company", "city", "experience", "posted_on"];

const els = {
  form: document.getElementById("filters"),
  city: document.getElementById("city"),
  query: document.getElementById("query"),
  status: document.getElementById("status"),
  retry: document.getElementById("retry"),
  list: document.getElementById("jobs"),
};

const dateFormat = new Intl.DateTimeFormat("en-IN", {
  day: "numeric",
  month: "short",
  year: "numeric",
  timeZone: "UTC",
});
let feed = [];

function isValidJob(job) {
  return job !== null && typeof job === "object" && REQUIRED_FIELDS.every((f) => typeof job[f] === "string");
}

function safeUrl(url) {
  try {
    const parsed = new URL(url);
    return parsed.protocol === "https:" || parsed.protocol === "http:" ? parsed.href : null;
  } catch {
    return null;
  }
}

function formatDate(isoDate) {
  const date = new Date(`${isoDate}T00:00:00Z`);
  return Number.isNaN(date.getTime()) ? isoDate : dateFormat.format(date);
}

function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

function renderCard(job) {
  const card = el("li", "card");
  card.append(el("h2", "card-title", job.title), el("p", "card-company", job.company));

  const meta = el("p", "card-meta");
  const posted = el("time", null, formatDate(job.posted_on));
  posted.dateTime = job.posted_on;
  meta.append(`${job.city} · ${job.experience} · `, posted);
  card.append(meta);

  const href = safeUrl(job.url);
  if (href) {
    const link = el("a", "card-link", "View job");
    link.href = href;
    link.target = "_blank";
    link.rel = "noopener noreferrer";
    link.setAttribute("aria-label", `View ${job.title} at ${job.company}`);
    card.append(link);
  }
  return card;
}

function setStatus(message, isError = false) {
  els.status.textContent = message;
  els.status.classList.toggle("error", isError);
  els.retry.hidden = !isError;
}

function render() {
  const results = filterJobs(feed, els.city.value, els.query.value);
  els.list.replaceChildren(...results.map(renderCard));
  const count = results.length;
  setStatus(count ? `${count} job${count === 1 ? "" : "s"} found` : "No jobs match your filters.");
}

function populateCities() {
  const cities = [...new Set(feed.map((j) => j.city))].sort((a, b) => a.localeCompare(b));
  els.city.replaceChildren(new Option("All cities", ""), ...cities.map((c) => new Option(c, c)));
}

async function load() {
  setStatus("Loading jobs…");
  els.list.replaceChildren();
  els.city.disabled = els.query.disabled = true;
  try {
    const response = await fetch(DATA_URL, { cache: "no-cache" });
    if (!response.ok) throw new Error(`HTTP ${response.status} loading ${DATA_URL}`);
    const data = await response.json();
    if (!Array.isArray(data)) throw new Error("Job data is not a list");

    const valid = data.filter(isValidJob);
    if (valid.length < data.length) console.warn(`Skipped ${data.length - valid.length} malformed job record(s)`);
    feed = newestFirst(fresherFeed(valid));
  } catch (error) {
    console.error(error);
    setStatus("Couldn't load jobs. Check your connection and try again.", true);
    return;
  }
  populateCities();
  els.city.disabled = els.query.disabled = false;
  render();
}

els.form.addEventListener("submit", (event) => event.preventDefault());
els.city.addEventListener("change", render);
els.query.addEventListener("input", render);
els.retry.addEventListener("click", load);
load();
