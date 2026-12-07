# 02 – Bug fixes and Search API

## Prompt (verbatim)

Continue from Phase 1 RCA. The interrupted implementation has been stashed. Use `ISSUE.md` and `README.md` as the source of truth.

**Bug resolution**
- Apply the identified city normalization, experience parsing, and deduplication fixes.
- Preserve existing contracts and original tests.
- Add targeted regression tests and establish a passing baseline.

**Backend implementation**
- Implement `search(jobs, city=None, role_contains=None, fresher_only=True)` in `jobfeed/feed.py` with the exact signature.
- Support case-insensitive city/role filtering, city aliases, and fresher-only filtering.
- Expose `GET /jobs?city=Pune&q=analyst`.
- Return JSON sorted newest first.
- Reuse existing logic and choose the simplest suitable HTTP implementation.
- Handle invalid inputs, empty results, missing data, and runtime failures with safe, explicit fallbacks.

**Engineering guardrails**
- Minimal, readable, maintainable, PEP 8-compliant code.
- Prioritize correctness, security, reliability, and hidden-test compatibility.
- No hardcoding, silent exception suppression, unnecessary dependencies, arbitrary restrictions, redundant abstractions, or unrelated refactoring.
- Do not sacrifice readability or validation to reduce line count.

**Validation**
- Test individual/combined filters, aliases, case-insensitivity, sorting, fresher filtering, boundary conditions, and HTTP failure paths.
- Run the complete test suite without editing original tests.
- Review the final diff for regressions and unnecessary code.

**AI audit**
- Preserve the previously submitted Phase 2 prompt as `ai-prompts/02-search-api-interrupted.md`.
- Save this prompt verbatim as `ai-prompts/02-search-api.md`.
- Update `token-usage.md` using actual available metrics or N/A.
- Reuse context and minimize redundant reads, tool calls, and verbose outputs.

Report test results, modified files, technical decisions, assumptions, and unresolved limitations.

Implement only the required backend scope. Defer final `NOTES.md` and Git commits until review. Do not implement frontend or additional infrastructure.
