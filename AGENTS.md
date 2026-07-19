# Repository instructions

## Goal and scope

This repository delivers an independently runnable patent-drafting Agent. The current product surface is the local Agent workflow and CLI only.

- Do not add a frontend, FastAPI or another Web API, backend service, deployment platform, database service, or multi-tenant/user system unless a later phase explicitly authorizes it.
- Reuse the vendored `vendor/patent-disclosure-skill/` prompts, templates, document tools, and CNIPA tool before designing replacements.
- Use Qwen through the OpenAI-compatible adapter; configuration and secrets come from an ignored `.env` or process environment.
- Prefer the vendored CNIPA Patent Gazette tool for patent search. Do not silently substitute another search provider.
- Do not connect or refactor the user's existing local parsing service in the current phase.
- Every external capability must have an explicit Fake or Fixture test path. Fixture success must never be reported as real external success.
- Never print, commit, snapshot, or log API keys, complete confidential technical materials, or sensitive prompt bodies.
- Keep project-owned Runner, Adapter, state, and CLI code outside the vendor directory.

## Development workflow

- Before each later task, rediscover and reread every applicable `AGENTS.md` in scope.
- Preserve existing user work and inspect Git status before editing.
- After each implementation phase, run relevant tests, review the complete diff, update status/changelog evidence, and create one intentional local Git commit when the phase passes.
- Do not push unless the user explicitly requests it.
- Keep `runs/`, `outputs/`, local cases, logs, `.env`, and virtual environments untracked.
