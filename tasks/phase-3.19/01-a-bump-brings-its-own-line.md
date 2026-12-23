# 01 — A bump brings its own line

**Depends on:** — (pull request #70, the pin at MeshCore `repeater-v1.19.0`, and release v0.1.10 are on `main`).
**Spec:** `.github/workflows/upstream.yml` (*Move the pin and open the pull request*, ~L196–232: what the bump's one commit holds; the rehearsal, ~L94–111); `tools/upstream-check.ps1`; `docs/upstream.md` (tier one: *a person merges it*; *The pin's history*); `tools/release/gate.py` (the refusals, ~L10–15 and ~L107–112) and `release_notes.py` (`line_of` ~L119: one line, at most 240 characters, plain words; `merge_order` ~L151); `docs/release.md` (*The notes*, ~L209; *When a release is refused*, ~L271); `tasks/RUNBOOK.md` section 2 (the line a task leaves); `release-notes/unreleased/`.
**Size:** one session, a short one.
**Model:** claude-opus-5

## Goal

On 23 December Thomas merged the weekly bump to MeshCore `repeater-v1.19.0` (pull request
#70, green, no session needed) and pressed the release. The gate refused it in fourteen
seconds, four times (releases #15 to #18):

    there is nothing to release: no release note is waiting in release-notes/unreleased/

Thomas: *"that seems like a bug in the pipeline to not generate a releasenote from
upstream builds?"* It is. A release needs a waiting line, a task leaves one in its own
pull request, and the bump's pull request is made by a workflow that leaves none. So the
one change a person with a radio notices most, which MeshCore the repeater is, could not
be released by itself. The line was added by hand that evening (pull request #71) and
v0.1.10 went out.

## Deliverables

1. **The bump's commit carries a line**: `release-notes/unreleased/upstream-<tag>.md`, in
   the same commit as the pin, written by the workflow from the two tags it already has.
   One sentence, by the rules `line_of` holds: that the repeater is built on MeshCore
   `<new>` where it was `<old>`. No list of upstream's changes: the pull request's body has
   them, and a person who wants one in the notes edits the line before merging.
2. **The pull request's body says so**: that the line is there, what it says, and that it
   may be edited before the merge.
3. **A sync task's session keeps or rewrites that line** and does not add a second for the
   same bump: `tasks/sync/TEMPLATE.md` and `tasks/RUNBOOK.md` say it.
4. **The rehearsal proves it**: a rehearsed bump's branch holds the file, and the gate,
   asked of that branch, finds a waiting line. And a host test of the line the workflow
   writes against `line_of`, for a tag of today's form.
5. **`docs/upstream.md` and `docs/release.md`** say in a sentence each that a green bump
   can be released as it is.

## Acceptance criteria

- [ ] A rehearsed bump leaves `release-notes/unreleased/upstream-<tag>.md` in its one commit, and `gate.py check` on that branch does not refuse for want of a line (the run's link, in the report).
- [ ] The line the workflow writes passes `line_of` for a `repeater-vX.Y.Z` tag (the test's name).
- [ ] A bump whose line is already there (a sync session's branch) gains no second file (the test's name, or the rehearsal's second run).
- [ ] The template and the runbook say what a sync session does with the line.
- [ ] `pio test -e native` green, every environment builds, the rails green, CI green.

## Out of scope

Upstream's change list in the notes. The Walter firmware's own bump of the agent core,
which has the same shape in its own repository. A release.
