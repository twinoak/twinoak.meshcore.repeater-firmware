#!/usr/bin/env python3
"""The top of a release's body: the lines the tasks left, and what no manifest can generate.

    python tools/release/release_notes.py top     > out/NOTES.md   (the body's top, as published)
    python tools/release/release_notes.py lines                    (the waiting lines, in order)
    python tools/release/release_notes.py move                     (after a release: publish, move on)
    python tools/release/release_notes.py upstream --tag repeater-v1.19.0 --previous-tag repeater-v1.18.0

**A task that changes something a person with a radio will notice leaves one line**, in its own
pull request, as `release-notes/unreleased/<task>.md`: one line, at most 240 characters, plain
words, about what will be noticed rather than about what was done. A change nobody can see - a
test, a refactoring, a workflow, a document - leaves no file (tasks/RUNBOOK.md section 2). Nothing
is summarised afterwards, because the moment the change is made is the only moment anybody knows
what it looks like from outside.

**The weekly MeshCore bump leaves one too**, and nobody spends a session on it: `upstream` above
writes `release-notes/unreleased/upstream-<tag>.md` out of the two tags, and
`.github/workflows/upstream.yml` runs it in the commit that moves the pin, so a green bump can be
released as it is. Which MeshCore a repeater is built on is the change a person with a radio
notices most, and before this the one pull request nobody writes a line in was that one: the
release of v0.1.10 was refused four times for want of it (tasks/phase-3.19/reports/01.md).

A release body is then two parts, in this order (docs/release.md, *The notes*):

  1. **this**: the waiting lines, in the order the tasks merged, and under them
     `release-notes/standing.md` - what every hand-written top used to repeat and no manifest can
     generate, *The Walter it goes with* first among it, which the task that changes it edits. It
     writes down a **need** - the least Walter an image works with - and not news: `current`,
     `latest` and a date are refused there (`check_standing`, docs/release.md);
  2. **what the tooling generates** from the manifest - which MeshCore this is, the files, what
     each one is for, the application region, where the flashing guide is - which
     `.github/workflows/release.yml` appends after this.

**A release with no waiting line is refused** before anything is built (tools/release/gate.py):
a release with nothing to say is a release nobody reads. A *rehearsal* is never refused; with
nothing waiting it prints one line saying so in place of the lines.

After the release is published the workflow calls `move`: the lines become
`release-notes/vX.Y.Z.md` - the body's top, as published, which is what the four tops written by
hand before this are - `release-notes/unreleased/` is emptied, and `VERSION` moves to the next
patch (tools/release/version.py). That move is one pull request, opened and merged by the
workflow itself.
"""

import argparse
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)

import version as version_module  # noqa: E402

NOTES_DIR = "release-notes"
UNRELEASED_DIR = "release-notes/unreleased"
STANDING_NAME = "standing.md"
STANDING_FILE = "release-notes/standing.md"

# What the standing paragraph may not say. It is repeated in the body of every release and is
# edited by no release, so what it writes down must be a **need** - the least Walter this image
# works with - and never news: a Walter release called *the current one*, or the day it came out,
# is true when it is typed and wrong by the other repository's next release, which nothing here
# can see. It said exactly that from November until v0.1.10 went out naming a Walter six releases
# behind (tasks/phase-3.19/02-the-walter-it-needs.md; docs/release.md, *The notes*). The words are
# this list and nowhere else; `currently` is in it because `\bcurrent\b` does not match it.
STANDING_FORBIDDEN_WORDS = ("current", "currently", "newest", "latest")

# And a date, in the forms this project writes one. A month's name counts only with a number
# beside it, because `an update may write` is a sentence this file has and not a date; a version
# is not a date either, and none of these matches `v0.1.7` or `link 1.3`.
MONTHS = ("january", "february", "march", "april", "may", "june", "july", "august", "september",
          "october", "november", "december")
_MONTH = "(?:" + "|".join(MONTHS) + ")"
STANDING_DATES = (
    ("a day and a month, as in 10 November",
     re.compile(r"\b\d{1,2}(?:st|nd|rd|th)?\s+" + _MONTH + r"\b", re.IGNORECASE)),
    ("a month and a year, as in November 2026",
     re.compile(r"\b" + _MONTH + r",?\s+\d{1,4}\b", re.IGNORECASE)),
    ("a date as in 2026-11-10", re.compile(r"\b\d{4}-\d{1,2}-\d{1,2}\b")),
    ("a date as in 10/11/2026", re.compile(r"\b\d{1,2}/\d{1,2}/\d{2,4}\b")),
    ("a year, as in 2026", re.compile(r"\b(?:19|20)\d{2}\b")),
)

# One line, and a bound on it: a release body that opens with a wall of text is one nobody reads,
# and the generated part below it already says everything a manifest knows. Two sentences fit.
MAX_LINE = 240

# X.Y.Z, and then whatever a build or a rehearsal appended: -dryrun, -dev, +<sha7>.
VERSION = re.compile(r"^(\d+\.\d+\.\d+)([-+].*)?$")

# What separates the two parts of a body. The blank line above it matters: a `---` directly under
# a paragraph is a setext heading in Markdown, and would turn the last line of the top into one.
DIVIDER = "\n---\n\n"


class NotesError(Exception):
    """Printed as it is."""


def tag_of(version):
    """`v0.1.0` of `0.1.0+abc1234`, and of `0.1.0`. The tag is the X.Y.Z and nothing else."""
    match = VERSION.match((version or "").strip())
    if not match:
        raise NotesError("%r is not a version this release tooling writes (X.Y.Z, with an "
                         "optional -pre-release or +build metadata after it)" % version)
    return "v" + match.group(1)


def notes_path(version, repo=REPO):
    """Where this version's notes live once they are published, relative to the repository."""
    return os.path.join(repo, NOTES_DIR, tag_of(version) + ".md")


def published(repo=REPO):
    """The names of the published notes: release-notes/vX.Y.Z.md, and not standing.md."""
    directory = os.path.join(repo, NOTES_DIR)
    if not os.path.isdir(directory):
        return []
    return sorted(name for name in os.listdir(directory)
                  if name.endswith(".md") and name != STANDING_NAME)


def hand_written(version, repo=REPO):
    """The text of release-notes/vX.Y.Z.md: a release's body as it was published.

    Written by hand for v0.1.0 to v0.1.3 and by `move` from this release on; either way it is the
    top of that release's body and nothing else. Raises NotesError when there is no such file or
    it holds nothing.
    """
    path = notes_path(version, repo)
    relative = os.path.relpath(path, repo).replace(os.sep, "/")
    if not os.path.isfile(path):
        raise NotesError(
            "%s is not in the repository, so %s has no published notes. A release writes that "
            "file itself, out of the lines waiting in %s/ (docs/release.md, *The notes*)."
            % (relative, tag_of(version), UNRELEASED_DIR))
    with open(path, "r", encoding="utf-8") as fh:
        text = fh.read()
    if not text.strip():
        raise NotesError("%s holds nothing. A release body's top is what a person reads first; "
                         "an empty one is a file somebody meant to write and did not." % relative)
    return text.strip() + "\n" + DIVIDER


# -------------------------------------------------------------- the line a task leaves behind

def unreleased_dir(repo=REPO):
    return os.path.join(repo, *UNRELEASED_DIR.split("/"))


def line_of(name, repo=REPO):
    """The one line of release-notes/unreleased/<name>, held to the format, or NotesError."""
    path = os.path.join(unreleased_dir(repo), name)
    relative = "%s/%s" % (UNRELEASED_DIR, name)
    with open(path, "r", encoding="utf-8") as fh:
        lines = [line.strip() for line in fh.read().splitlines() if line.strip()]
    if len(lines) != 1:
        raise NotesError(
            "%s is %d line(s); a release note is one line - what a person with a radio will "
            "notice, in a sentence or two (tasks/RUNBOOK.md section 2)." % (relative, len(lines)))
    text = lines[0]
    if len(text) > MAX_LINE:
        raise NotesError("%s is %d characters; the bound is %d (tasks/RUNBOOK.md section 2)."
                         % (relative, len(text), MAX_LINE))
    if text[0] in "-*#>|":
        raise NotesError("%s begins with %r; a release note is plain words - no list marker, no "
                         "heading, no table (tasks/RUNBOOK.md section 2)." % (relative, text[0]))
    return text


# ------------------------------------------------------ the line the weekly MeshCore bump leaves

# `repeater-v1.19.0` - the tag family this firmware is built on (spec/SYSTEM.md S-2,
# docs/upstream.md). `[meshcore].tag` of platformio.ini is one of these and nothing else, and
# tools/upstream-check.ps1 compares them by the X.Y.Z.
UPSTREAM_TAG = re.compile(r"^repeater-v(\d+\.\d+\.\d+)$")


def upstream_release(tag):
    """`1.19.0` of `repeater-v1.19.0`: which MeshCore release a repeater tag names."""
    match = UPSTREAM_TAG.match((tag or "").strip())
    if not match:
        raise NotesError("%r is not a MeshCore repeater tag (repeater-vX.Y.Z), and the pin is "
                         "always one of those (docs/upstream.md)." % tag)
    return match.group(1)


def upstream_note_name(tag):
    """What the bump's own line is called: upstream-<tag>.md, one file per tag.

    The name is the tag's, so a second call for the same bump finds the file the first one wrote
    rather than leaving a second line saying the same thing (write_upstream_note).
    """
    upstream_release(tag)
    return "upstream-%s.md" % tag.strip()


def upstream_line(tag, previous_tag):
    """The one sentence a bump leaves: which MeshCore the repeater is built on, and which it was.

    Not a list of what upstream changed - the bump's pull request body carries their commits, and
    a person who wants more than this in the notes edits the file before merging it
    (docs/upstream.md, tier one).
    """
    now, before = upstream_release(tag), upstream_release(previous_tag)
    if now == before:
        raise NotesError("%s is the tag the pin is already on, so there is no bump to write a "
                         "line about." % tag)
    return "The repeater is built on MeshCore %s (was %s)." % (now, before)


def write_upstream_note(tag, previous_tag, repo=REPO):
    """Put the bump's line in release-notes/unreleased/, unless it is already there.

    Returns (the path relative to the repository, the line that is now in it, whether this call
    wrote it). A bump that a session has taken over - a red one, tasks/sync/TEMPLATE.md - may have
    had its line rewritten by hand on the branch, and this must not add a second file beside it:
    an existing one is left exactly as it is and its line read back out.

    What is written is read back through `line_of`, so a line this ever generates that the format
    would refuse fails here, in the workflow that wrote it, and not at the release.
    """
    name = upstream_note_name(tag)
    line = upstream_line(tag, previous_tag)
    directory = unreleased_dir(repo)
    path = os.path.join(directory, name)
    relative = "%s/%s" % (UNRELEASED_DIR, name)
    if os.path.exists(path):
        return relative, line_of(name, repo), False
    if not os.path.isdir(directory):
        os.makedirs(directory)
    with open(path, "wb") as fh:
        fh.write((line + "\n").encode("utf-8"))
    return relative, line_of(name, repo), True


def _git(repo, arguments):
    """git, with nothing written: the empty string when there is no git or no repository here."""
    try:
        done = subprocess.run(["git", "-C", repo] + arguments, stdout=subprocess.PIPE,
                              stderr=subprocess.DEVNULL)
    except OSError:
        return ""
    if done.returncode != 0:
        return ""
    return done.stdout.decode("utf-8", "replace")


def merge_order(repo=REPO):
    """The names of release-notes/unreleased/*.md in the order the tasks merged.

    The commit that ADDED each file, along the trunk's first parent, so a file that arrived in a
    merged pull request is ordered by that merge and not by its file name (meshmaster.dk's
    tools/ci/Compile-ReleaseNotes.ps1 looks the same commit up for the same reason). A file git
    does not know yet - the one the task running right now is adding, or a scratch repository with
    no commits - comes after the ones it does, by name, which is the only order there is for it.
    """
    directory = unreleased_dir(repo)
    present = sorted(name for name in os.listdir(directory)
                     if name.endswith(".md")) if os.path.isdir(directory) else []
    known = []
    for arguments in (["log", "--reverse", "--first-parent", "--diff-filter=A", "--format=%H",
                       "--name-only", "--", UNRELEASED_DIR],
                      ["log", "--reverse", "--diff-filter=A", "--format=%H", "--name-only",
                       "--", UNRELEASED_DIR]):
        for raw in _git(repo, arguments).splitlines():
            line = raw.strip()
            if not line.startswith(UNRELEASED_DIR + "/"):
                continue
            name = line[len(UNRELEASED_DIR) + 1:]
            if name in present and name not in known:
                known.append(name)
        if len(known) == len(present):
            break
    return known + [name for name in present if name not in known]


def unreleased(repo=REPO):
    """[(name, line)] of the waiting notes, in the order the tasks merged."""
    return [(name, line_of(name, repo)) for name in merge_order(repo)]


def check_standing(text, where=STANDING_FILE):
    """Hold the standing paragraph to its one rule: a need, not news (docs/release.md).

    Raises NotesError naming what was found. `standing` below calls it, so a paragraph that has
    gone back to naming the Walter release of the day fails on the commit that writes it - in
    tools/verify.ps1 and in CI, through tools/release/selfcheck.py - rather than in the body of a
    release somebody reads six weeks later. A release-notes/vX.Y.Z.md already published is never
    held to it: what a release said is what it said, and `hand_written` is what reads those.
    """
    for word in STANDING_FORBIDDEN_WORDS:
        found = re.search(r"\b%s\b" % word, text, re.IGNORECASE)
        if found:
            raise NotesError(
                "%s says %r. The standing paragraph names the Walter an image *needs* - the least "
                "link version and the release that first spoke it - and never which Walter release "
                "is the newest, because this repository cannot see the other's releases and a "
                "release of this one is not published again when it publishes (docs/release.md, "
                "*The notes*)." % (where, found.group(0)))
    for what, pattern in STANDING_DATES:
        found = pattern.search(text)
        if found:
            raise NotesError(
                "%s carries %s (%r). A need has no date: the standing paragraph is what every "
                "release body repeats, and a day written into it is wrong by the next release of "
                "the other box (docs/release.md, *The notes*)." % (where, what, found.group(0)))
    return text


def standing(repo=REPO):
    """release-notes/standing.md: what every top repeats and no manifest can generate.

    Held to `check_standing`: a need, not news.
    """
    path = os.path.join(repo, *STANDING_FILE.split("/"))
    if not os.path.isfile(path):
        raise NotesError(
            "%s is not in the repository, and it is what every release body says that no manifest "
            "can generate - *The Walter it goes with* first among it. The task that changes one "
            "of those things edits that file (docs/release.md, *The notes*)." % STANDING_FILE)
    with open(path, "r", encoding="utf-8") as fh:
        text = fh.read()
    if not text.strip():
        raise NotesError("%s holds nothing." % STANDING_FILE)
    return check_standing(text.strip()) + "\n"


def compiled_top(repo=REPO, version=None):
    """The top of the body of the release VERSION names: the lines, then the standing paragraph.

    The same bytes for a release and for a rehearsal of one - that is what makes a rehearsal worth
    running - so the heading carries the version the repository names and not the build's own
    0.0.0-dryrun.
    """
    version = version or version_module.read(repo)
    lines = unreleased(repo)
    if not lines:
        raise NotesError(
            "no release note is waiting in %s/, so there is nothing to release. A task that "
            "changes something a person with a radio will notice leaves one line there, in its "
            "own pull request (tasks/RUNBOOK.md section 2); a release with nothing to say is one "
            "nobody reads, and that is refused before anything is built." % UNRELEASED_DIR)
    body = ["## What is new in %s" % version_module.tag(version), ""]
    body += ["- %s" % text for _, text in lines]
    return "\n".join(body) + "\n\n" + standing(repo)


def nothing_waiting(repo=REPO, version=None):
    """What a rehearsal prints in place of the lines: there are none, and why that is no failure."""
    version = version or version_module.read(repo)
    return ("**No release note is waiting.** `%s/` is empty, so `%s` has nothing to say yet and a "
            "release of it is refused before anything is built; a rehearsal is not "
            "(`tools/release/gate.py`).\n"
            % (UNRELEASED_DIR, version_module.tag(version)))


def top(repo=REPO, version=None, require=True):
    """The body's top with the divider under it. require=False: a rehearsal, which may have none."""
    try:
        text = compiled_top(repo, version)
    except NotesError:
        if require:
            raise
        text = nothing_waiting(repo, version)
    return text.strip() + "\n" + DIVIDER


# -------------------------------------------------------------- the move, after a release is out

def move(repo=REPO, version=None):
    """Publish the waiting lines as release-notes/vX.Y.Z.md, empty unreleased/, move VERSION on.

    What the workflow runs once the release is out, in the working tree it then files as one pull
    request. Returns (the version released, the one after it, the names it took).
    """
    version = version or version_module.read(repo)
    text = compiled_top(repo, version)
    names = [name for name, _ in unreleased(repo)]
    path = notes_path(version, repo)
    if os.path.exists(path):
        raise NotesError("%s is already in the repository: %s has been published before, and its "
                         "notes are not written twice."
                         % (os.path.relpath(path, repo).replace(os.sep, "/"),
                            version_module.tag(version)))
    with open(path, "wb") as fh:
        fh.write(text.encode("utf-8"))
    for name in names:
        os.remove(os.path.join(unreleased_dir(repo), name))
    after = version_module.next_patch(version)
    version_module.write(after, repo)
    return version, after, names


# ---------------------------------------------------------------------------------- the command

def _write_utf8(text):
    """The bytes, as UTF-8, and not through whatever encoding the console happens to have: these
    notes become a release body, and on Windows sys.stdout would quietly write cp1252 - an em dash
    as 0x97 - into a file GitHub then reads as UTF-8 (found while diffing the rehearsed body
    against the published one, p3.7-01). A stdout a test has replaced has no .buffer."""
    stream = getattr(sys.stdout, "buffer", None)
    if stream is None:
        sys.stdout.write(text)
    else:
        sys.stdout.flush()
        stream.write(text.encode("utf-8"))
        stream.flush()


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="The top of a release's body, from %s/ and %s."
                    % (UNRELEASED_DIR, STANDING_FILE))
    parser.add_argument("what", choices=("top", "lines", "move", "upstream"),
                        help="top: the body's top. lines: the waiting lines. move: publish them. "
                             "upstream: leave the MeshCore bump's own line")
    parser.add_argument("--repo", default=REPO, help="the repository root")
    parser.add_argument("--version", default=None,
                        help="the version being released; VERSION's own unless given")
    parser.add_argument("--rehearsal", action="store_true",
                        help="top: nothing waiting is a line saying so rather than a refusal")
    parser.add_argument("--tag", default="",
                        help="upstream: the MeshCore tag being adopted, repeater-vX.Y.Z")
    parser.add_argument("--previous-tag", default="",
                        help="upstream: the tag the pin is moving off")
    parser.add_argument("--github-output", action="store_true",
                        help="upstream: also append note_path/note_line/note_written to "
                             "$GITHUB_OUTPUT, for .github/workflows/upstream.yml")
    args = parser.parse_args(argv)

    try:
        if args.what == "upstream":
            path, line, written = write_upstream_note(args.tag, args.previous_tag, args.repo)
            print("%s: %s" % (path, line) if written
                  else "%s is already there and is left as it is: %s" % (path, line))
            output = os.environ.get("GITHUB_OUTPUT", "")
            if args.github_output and output:
                with open(output, "a", encoding="utf-8") as fh:
                    fh.write("note_path=%s\n" % path)
                    fh.write("note_line=%s\n" % line)
                    fh.write("note_written=%s\n" % ("true" if written else "false"))
            return 0
        if args.what == "top":
            _write_utf8(top(args.repo, args.version, require=not args.rehearsal))
        elif args.what == "lines":
            for name, text in unreleased(args.repo):
                print("%s: %s" % (name, text))
        else:
            released, after, names = move(args.repo, args.version)
            print("%s/%s.md: %d line(s) out of %s/, which is now empty"
                  % (NOTES_DIR, version_module.tag(released), len(names), UNRELEASED_DIR))
            print("%s: %s -> %s" % (version_module.VERSION_FILE, released, after))
    except (NotesError, version_module.VersionError) as exc:
        sys.stderr.write("error: %s\n" % exc)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
