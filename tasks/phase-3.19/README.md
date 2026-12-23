# Phase 3.19 — a bump that can be released

Written on 23 December, the evening v0.1.10 went out on MeshCore 1.19.0.

**What was asked.** Thomas, 23 December, of a release refused for want of a note: *"that
seems like a bug in the pipeline to not generate a releasenote from upstream builds?"*,
and after v0.1.10 was out: *"create tasks to fix the issues"*.

**What was found.**

- **A green bump could not be released by itself.** The bump's pull request (#70) is the
  workflow's and carries no line; the gate refuses a release with none. Four refusals,
  then a line by hand (#71).
- **The release's standing paragraph names Walter v0.1.4 as *the current release***, with
  its date. The Walter is at 0.1.16.

**What this pile builds.** 01: the bump's commit carries its own line. 02: the standing
paragraph says the Walter the image needs, and a check keeps news out of it.

**Chosen by me, his to change before the run:**

- **The bump's line is one sentence from the two tags**, not upstream's change list.
- **The paragraph names a need** (the least link, the first Walter that spoke it), since
  this repository cannot look up the other's releases.

## Order and dependencies

| # | Task | Depends on | What it leaves behind |
|---|---|---|---|
| 01 | [a-bump-brings-its-own-line](01-a-bump-brings-its-own-line.md) | — | a release line in the weekly bump's own commit, said in its pull request, kept by a sync session, proven by the rehearsal |
| 02 | [the-walter-it-needs](02-the-walter-it-needs.md) | — | a standing paragraph that names the least Walter an image needs, with a check that refuses *current* and a date |

```powershell
.\tasks\run-all.ps1 -Phase '3.19'
```

## Before the run (Thomas)

- Nothing. The notes pull request of v0.1.10 (#72) was merged on 23 December (8ea55b5),
  and the repository has no open pull request.

## Models

- **Opus**: 01, 02.

## Afterwards (Thomas)

- Nothing waits for a release of this. The next bump shows 01 by itself.

## Follow-ups

Review findings go into [FOLLOWUPS.md](FOLLOWUPS.md).
