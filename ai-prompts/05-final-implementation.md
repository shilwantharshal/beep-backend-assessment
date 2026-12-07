# 05 – Final implementation (frontend and cleanup)

## Prompt (verbatim)

Complete the remaining assessment work using `ISSUE.md` and `README.md` as the source of truth. Preserve the verified backend implementation and all 39 passing tests.

**Frontend**
- Build a clean, professional, mobile-first job feed using vanilla HTML, CSS, and JavaScript.
- Use `data/jobs.json` as the data source, with fresher filtering, city selection, and case-insensitive role search.
- Maintain consistency with backend normalization, deduplication, experience filtering, and newest-first sorting. Avoid duplicating business logic where practical.
- Include loading, empty, and error states with accessible controls and responsive layouts.
- Prepare for static deployment on Vercel or GitHub Pages. Verify relative paths and deployment compatibility.
- No unnecessary frameworks, dependencies, animations, or unrequested features.

**Code quality and reliability**
- Keep code minimal, readable, modular, and maintainable.
- Preserve existing backend contracts and working logic.
- Validate inputs, handle failures explicitly, and provide safe fallbacks without masking defects.
- Review frontend security, unsafe DOM rendering, data integrity, and backend/frontend consistency.

**Repository cleanup**
- Remove unused code, imports, temporary scripts, generated caches, redundant files, and unnecessary artifacts.
- Preserve original tests and meaningful regression/API tests. Remove only demonstrably redundant test cases.
- Keep token logs and interrupted implementation artifacts local; preserve all actual prompts for submission disclosure.
- Verify `.gitignore` and check for exposed secrets.
- Do not delete the stash or rewrite Git history without approval.

**Final validation**
- Rerun the complete backend test suite.
- Verify API responses, frontend filters, responsive layouts, error states, and data consistency.
- Update `README.md` with backend setup, frontend usage, testing, and deployment instructions.
- Keep `NOTES.md` within the required 10-line limit.
- Save this prompt verbatim as `ai-prompts/05-final-implementation.md`.
- Update local token records using actual available metrics or N/A.

Reuse existing context, minimize token consumption, and avoid unnecessary refactoring.

Report final repository structure, changes, removed files with reasons, test results, deployment steps, assumptions, and unresolved limitations. Do not commit, push, or deploy until reviewed.
