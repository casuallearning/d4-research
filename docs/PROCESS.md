# Process

How work flows through this repo. Full discipline: nothing lands on `main` outside a PR.

## Work tracking

- **Epics** — GitHub issues labeled `epic`, tied to the [Season 14 milestone](https://github.com/casuallearning/d4Research/milestone/1). Each has a win condition and a workstream checklist. The roadmap (`ROADMAP.md`) is the index.
- **Stories** — issues labeled `story`, referencing their epic (`Part of #N`). A story is one PR-sized unit of work.
- **Debt** — issues labeled `debt` mirror entries in `KNOWN_GAPS.md` when they become active. KNOWN_GAPS remains the authoritative ledger; an issue is opened when a gap's reactivation trigger fires.

## Branch & PR flow

1. Branch from `main`: `epic-N/short-description` (or `fix/`, `process/` for non-epic work).
2. Commit early, push, open a PR against `main`. The PR template asks for provenance on any game-mechanic claim — fill it honestly.
3. CI must pass (pytest; data-dependent tests self-skip in CI since the Maxroll catalog and KB are local-only).
4. **Review before merge.** Solo repo, so review = adversarial agent review (`/code-review`, sim-verifier agent, or a Band review for big arcs). The review summary goes in a PR comment. "Looks fine to me, the author" does not count — this rule exists because of a real retraction (2026-04-24).
5. Squash-merge. Delete the branch.

## Claims discipline (applies to PRs, build logs, KB writes)

These predate the repo process and are non-negotiable:

- **Provenance tag on every game-mechanic claim**: catalog-grounded, guide-cited, Phil-tested, or explicitly `synthesized` (= untrusted until verified).
- **Vibes require direct testimony** — a `user_vibes` KB entry needs Phil's actual words, not a synthesis of them.
- **Verdicts require adversarial review** — any "X is better than Y" delivered as a conclusion must have survived a review pass that tried to kill it.
- **Max-stack ceilings need an engine** — modeling a stacked mechanic at cap requires naming what sustains the stacks (the Banished Lord cliff lesson).
- **Negative claims need multiple modalities** (2026-06-11, the Tidal lesson). "Only X does Y" / "nothing else does Z" requires name-grep AND attribute-id/param grep AND a power/buff walk AND a desc-text check (markup-stripped), with the search manifest recorded next to the claim. A negative established by one grep is a hole, not a fact.
- **Web triangulation before promotion**. No [data]-derived claim about live game behavior becomes a standing verdict without a cross-check against live-game databases (wowhead / d4guides / the live maxroll site — distinct from our pinned catalog snapshot, which itself goes stale). The dump is one witness: it ships stale text, truncated formulas, and pre-rework names ("Tidal" was findable in 30 seconds of web search after an evening of dump archaeology).
- **The claims ledger** (`docs/effect-graph/claims-ledger.json`) is the registry of load-bearing claims: statement, provenance, the probes that established it, and dependencies. New load-bearing claims land in the ledger in the same PR; refuted ones get `status: "refuted"` with the refutation, never deleted.

## Scope honesty

Shipping a "minimal" version of something? The cut scope goes in `KNOWN_GAPS.md` with a reactivation trigger, in the same PR. Silent debt is the failure mode this file exists to prevent.

## Build logs

`docs/build-logs/` — one per season (plus extraordinary mid-season entries for big discoveries). See `docs/build-logs/README.md` for the format. The build log is the project's *product*; PRs are how we make it, the log is what we made.
