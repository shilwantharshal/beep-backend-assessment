# Token usage log

The Claude Code session does not expose per-turn token, cache or cost metrics to the model, so unavailable values are recorded as N/A rather than estimated. To fill them in, use `/cost` or the Anthropic Console usage page.

| # | Phase | Model | Input tokens | Output tokens | Cache read | Cache write | Cost (USD) | Notes |
|---|---|---|---|---|---|---|---|---|
| 01 | Bug analysis / RCA (no code) | claude-opus-5-5 (Claude Code, VS Code) | N/A | N/A | N/A | N/A | N/A | 4 source files read, 3 analysis runs, 2 audit docs written |
