# 02 — The Walter it needs

**Depends on:** —
**Spec:** `release-notes/standing.md` (*The Walter it goes with*); `docs/release.md` (*The notes*, ~L209–255); `tools/release/release_notes.py` (`standing` ~L185, `compiled_top` ~L200) and `test_release.py`; `spec/` (the link protocol's versions, read only); the published notes `release-notes/v0.1.5.md` to `v0.1.10.md`.
**Size:** one session, a short one.
**Model:** claude-opus-5

## Goal

Every release's body repeats one standing paragraph, and since November it has said:

> **`v0.1.4`** — the Walter firmware's current release, published 10 November 2026.

v0.1.10 said it again on 23 December, when the Walter's current release was 0.1.16 and
spoke link 1.3. The paragraph is written down because this repository's workflow cannot
read the Walter's, which is right. What is wrong is what it writes down: news (*the
current release*, a date), which is stale by the Walter's next release, where it should
write down a need (*the least Walter this image works with*), which changes only when a
task here changes it.

## Deliverables

1. **The paragraph says what the image needs**: the least link version, and the Walter
   release that first spoke it, with no *current* and no date. Read both out of the
   specification and the Walter's own release notes (its repository beside this one, read
   only) and say in the report where each figure came from.
2. **A check that keeps it so**: the release's own tests refuse a standing paragraph that
   calls a Walter release *current*, *newest* or *latest*, or that carries a date. The
   words are a list in one place.
3. **`docs/release.md`**, *The notes*, says the rule in two sentences: a need, not news;
   edited by the task that raises the need.
4. Published notes are not rewritten: what a release said is what it said.

## Acceptance criteria

- [ ] `release-notes/standing.md` names the least link and the Walter release that first spoke it, with the source of each in the report, and no date and none of the listed words.
- [ ] The check refuses a paragraph with *current* in it and one with a date, and passes the new one (the tests' names).
- [ ] `release-notes/v*.md` are byte for byte what they were.
- [ ] `pio test -e native` green, every environment builds, the rails green, CI green.

## Out of scope

Reading the Walter's repository from the workflow. The rest of the standing text. A
release.
