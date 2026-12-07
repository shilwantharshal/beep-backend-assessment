# 04 – Final validation

## Prompt (verbatim)

Perform the final acceptance review against `ISSUE.md` and `README.md`.

- Verify all mandatory requirements and exact function signatures.
- Review the Git diff for unintended changes, redundant code, security risks, and hidden-test compatibility.
- Confirm original tests are unchanged and rerun the complete suite.
- Verify API startup and actual HTTP responses using `data/jobs.json`.
- Create `NOTES.md` (maximum 10 lines) covering what broke, root causes, fixes, discarded approaches, and genuine limitations.
- Update `README.md` with concise setup, test, server startup, and API usage instructions.
- Verify `.gitignore`, repository hygiene, and absence of secrets or temporary artifacts.
- Preserve all AI prompts for submission disclosure; keep token records local.
- Save this prompt verbatim as `ai-prompts/04-final-validation.md`.

Avoid further refactoring or feature additions unless a concrete defect or requirement violation is found. Reuse context and keep token usage minimal.

Report final acceptance results, changed files, unresolved limitations, and suggested Git commit grouping. Do not commit or push.
