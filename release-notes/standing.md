## The Walter it goes with

**This image needs the box link at `1.0`, which every Walter firmware there has ever been
speaks**: the Walter's first release, **`v0.1.0`**, spoke link 1.0, and version 1 of the link has
only ever added to itself since. This firmware speaks **link 1.3** and answers a session in the
highest version both boxes know, so a Walter that speaks less gets the session it always got —
byte for byte and packet for packet. **No Walter has to be updated for this image.** The one
thing a session below 1.3 does without is the flood scope: a flood this radio sends for its
Walter goes out with no transport code, as every one of them did before 1.3. Walter **`v0.1.7`**
is the first release that speaks 1.3.

What stands here is a need and not news — the least Walter this image works with — so it changes
when a release of this repository raises it and never when the Walter publishes one. A release
that does raise it says so in its own line above, and this paragraph is edited in the same pull
request.

This repository's release workflow cannot read the Walter's repository — one token, one
repository — so the Walter it goes with is written down here rather than looked up, and a release
never waits on the other box to be asked.

## Where the rest of it is

**How to flash it**, what to check afterwards and the admin password nobody knows until somebody
sets one: `docs/flashing.md`, linked under *Flashing one* below at this release's own tag. Which
file is the repeater and which is the scanner, which MeshCore this is, what every file in the
release is for and the application region an update may write are all under that divider too —
read out of the manifest this release carries, so they are this release's and not a memory of the
last one's.

**The key is unchanged** unless a line above says otherwise: release key `73efdd383a957596`, the
same one that signs the Walter firmware's releases (`keys/release.pub`).
