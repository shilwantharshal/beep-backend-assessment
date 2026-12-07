# 01 – Bug analysis and fixes

## Prompt (verbatim)

Act as a senior Python backend engineer. Review `README.md`, `ISSUE.md`, and relevant source files to understand requirements, architecture, data flow, dependencies, and test coverage.

**Debugging:**
- Run baseline tests; capture failure evidence, stack traces, and reproduction steps.
- Compare expected vs. actual behavior and perform RCA for all three failures.
- Assess invariants, guardrails, edge cases, boundary conditions, blast radius, and side effects.
- Implement minimal root-cause fixes and targeted regression tests.
- Rerun the complete test suite.

**Constraints:**
- Preserve existing architecture, interfaces, and working functionality.
- No hardcoding, test manipulation, unnecessary dependencies, abstractions, or unrelated refactoring.
- Prioritize correctness, security, maintainability, and minimal code changes.

**Token efficiency:**
- Read only relevant files; avoid repeated scans and redundant tool calls.
- Reuse existing context and keep outputs concise.
- Avoid dumping entire files, verbose logs, or repetitive explanations.

**AI audit trail:**
- Create `ai-prompts/01-bug-analysis-and-fixes.md` containing this exact prompt.
- Maintain `ai-prompts/token-usage.md` with phase, model, input/output tokens, cache usage, and cost where available.
- Record unavailable metrics as N/A; never fabricate token counts.
- Track subsequent prompts verbatim.

**Report:** RCA, modified files, technical rationale, before/after test results, token usage, assumptions, and unresolved issues.

Keep changes production-quality and proportionate to scope. Do not implement the Search API yet and do not write code yet

## Outcome (phase 1: analysis only, no code changed)

Baseline: `pytest -q` (Python 3.11.9) -> 3 failed, 0 passed.

| Test | Actual | Root cause (`jobfeed/feed.py`) | Proposed fix |
|---|---|---|---|
| `test_city_aliases_ignore_case` | `normalize_city("Bangalore") == "Bangalore"` | L12: alias lookup uses the raw-case string, but `CITY_ALIASES` keys are lowercase | Look up `c.lower()` |
| `test_min_years_takes_the_lowest_number` | `min_years("0-2 yrs") == 2` | L20: `int(nums[-1])` takes the upper bound of a range | `min(map(int, nums))` |
| `test_dedupe_ignores_case_and_tracking_params` | 2 records kept | L31: key compares raw-case strings | Key on case-folded company/title + normalized, case-folded city. URL is not in the key, so tracking params need no handling |

Data impact (325 posts): fresher feed goes from 132 to 176. 92 posts were wrongly excluded ("0-2 yrs", "1-3 years"). Dedupe on the normalized city also merges 7 alias duplicates (for example Gurgaon/Gurugram). The current feed also leaks the unaliased cities "Delhi", "Gurgaon" and "Navi Mumbai".

Status: fixes proposed and waiting for approval. Regression tests will go in a new test file, and existing tests will not be edited.
