# Repository instructions

## Product boundary

This repository delivers an independently runnable patent-drafting Agent through a
local workflow and CLI.

- Do not add a frontend, Web/FastAPI service, database, deployment platform, or
  multi-user system without explicit phase authorization.
- Use Qwen only through the OpenAI-compatible adapter. Keep configuration in an
  ignored `.env` or the process environment.
- Prefer the vendored CNIPA Patent Gazette tool. Do not silently substitute another
  search provider or connect the user's separate local parsing service.
- Patent outputs are reviewable drafts. Do not encode or claim legal conclusions.

Whole-project or competition incompleteness does not authorize Patent Agent
development. Frontend/backend platform work, Demo, UAT, user recruitment,
competition materials, and organization of professional review are not
repository defects unless the Human explicitly reassigns them. A project-level
open item becomes Patent Agent work only when evidence shows a concrete
Agent-owned defect or the Human changes the responsibility boundary. Held or
deferred branches require their recorded reopen condition or explicit Human
authorization before implementation.

## Authority routing

Use the instruction chain already loaded for the task, then read only the closest
task-specific authorities. Start at `docs/README.md` for the documentation, code,
test, script, benchmark, current-state, release-evidence, and history map.

- User operation: `README.md`, `QUICK_START.md`, and `docs/DELIVERY_GUIDE.md`.
- Architecture and durable contracts: `docs/PATENT_DRAFTING_AGENT_DESIGN.md` plus
  the focused contract documents linked from `docs/README.md`.
- Current development state: `docs/PROJECT_STATUS.md`.
- Release history: Git tags and `docs/CHANGELOG.md`; frozen evidence remains in its
  existing evidence documents and paths.
- Historical phase evidence: `docs/PHASE_RESULT.md` and `docs/pilots/`.
- Deferred work: the current-priority section of `docs/FUTURE_IMPROVEMENTS.md`.

Do not duplicate these documents inside repository instructions or treat a
historical phase report as the current-state interface.

## Protected contracts and boundaries

- Keep project-owned Runner, Adapter, state, and CLI code outside
  `vendor/patent-disclosure-skill/`. Reuse the vendored prompts, templates, document
  tools, and CNIPA tool before designing replacements; do not casually rewrite
  vendored source or its provenance.
- Preserve Run/Resume identity, input snapshots, Manifest and artifact hashes,
  revision/revalidation lineage, and historical Run readability.
- Preserve explicit real/Fake/Fixture classification. Every external capability
  needs a Fake or Fixture test path, and Fixture success must never be reported as
  real external success.
- Never print, commit, snapshot, or log API keys, complete confidential materials,
  sensitive prompt bodies, or unredacted external payloads.
- Real or paid Qwen/CNIPA calls require explicit task authorization and must not be
  used for routine repository validation.

## Change and validation routing

- Preserve user work and inspect Git status before editing. Keep `runs/`, `outputs/`,
  local cases, logs, `.env`, distributions, caches, and virtual environments
  untracked and out of unrelated cleanup.
- Prefer stable paths and index-first documentation improvements. Before moving a
  published or verifier-referenced path, inspect all references and delivery/frozen
  evidence contracts.
- Documentation-only changes require Markdown/link/static checks, the repository
  verifier, and complete diff review.
- Runtime, import, or test changes require focused offline tests first; run the full
  offline suite when the affected surface or regression risk justifies it.
- Delivery changes also require delivery build/verifier coverage. Fake and Fixture
  checks prove only their declared engineering contracts.

## Git and release safety

- Make commits only when the user requests them or when the loaded task explicitly
  requires a repository-level checkpoint. Keep each commit intentional and scoped.
- Do not push, merge, move tags, create releases, deploy, or write external services
  unless the user explicitly requests that action.
- Treat public release `v1.0.2` and its history as frozen and immutable.
