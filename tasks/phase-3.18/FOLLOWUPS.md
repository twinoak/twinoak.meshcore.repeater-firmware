# Phase 3.18 — follow-ups

Items for a later task of this phase are tagged with it. Only the reviewer ticks an item.

- [ ] **[later: meshmaster.dk] A choice on the session form for a site with a loud
  neighbour** (Thomas, 26 November). Waits for `garden-f`: which gain, and what its levels
  are worth.
- [ ] **[later: meshmaster.dk and the Walter] Forty characters hold no more words.** The
  proposal's two `stepped` lines are exactly forty, so `gain<N>` does not fit behind them:
  `scope 863.118 876.118 250 0 1000 stepped`. Either the proposal's spans are typed shorter
  or a step's line grows, which is the contract's and the Walter's `kCommandMax`.
- [ ] **[later] Is the rise there for the repeater's own receiver too?** A LoRa-mode
  `dwell` 1 MHz beside the neighbour can be typed today (`dwell 870.618 80 250`): its
  windows' strongest reading while the neighbour sends says it.
- [ ] **[later] What the rise means for a repeater here:** while that neighbour talks, a
  receiver within about 4 MHz of it hears nothing weak. On its own channel that is so
  anyway.

## The review of 01 (26 November): the report alone, and rightly

Read: the whole report. No file under `src/`, `test/`, `tools/` or `docs/` changed (#69,
main 5fad148). The session did what the task's first step told it to: Semtech's data sheet
(Rev 2.2, 6.1.6) names a manual gain mode in one line of a calibration procedure and
nothing of Semtech's says how it is entered: not the register map, not `sx126x_driver`, not
its spectral-scan example, not an application note. Table 6-4's thirteen entries are
corrections, one a gain, and select nothing. So there is no `gain<N>`, no `held=`, no
`garden-f`, and nothing to release.

- [x] **[none] My task read 6.1.6 as a gain control one can set.** It is a calibration
  section (the report's deviation 2). A later task starts from the report's reading.
- [ ] **[Thomas to decide] The leads that are not Semtech's**, described in the report and
  not used: RadioLib's third value of the gain register, `0xCB` (which this firmware's
  `hist` already runs with, through RadioLib's spectral scan); the AGC registers ST names
  for the same die; a module vendor's note on 0x08B5. Trying them is writing undocumented
  registers on a receive-only scanner that resets its chip at every scope.

## Session 16 (26 November, 18:17 CET): what the unit can say today

Run on the scanner of 0.1.9, Walter 0.1.14; every line taken; 1 333 lines.

- [x] **[measured] `noboost` takes 33 dB off the rise.** `scope 868.618 870.618 250 0 1000
  boost` against the same with `noboost`, 85 s each. With `boost` (6 frames holding the
  neighbour): the span beyond 0.3 MHz from the signal reads -70 to -73 dBm, flat. With
  `noboost` (12 frames): -104 to -109 dBm in every one of them, a skirt that falls from
  -80 dBm at 80 kHz to -105 at 0.6 MHz and -110 at 0.9 MHz. The quiet floor is -122 dBm in
  both and the neighbour's own channel reads -36 to -39 in both. So the one gain Semtech
  documents is most of the lever, and the scanner's default (boosted) is the worse choice
  beside a loud neighbour. One session, one step each.
- [x] **[measured] The rise is there for a LoRa-mode receiver too, and it ends before 6
  MHz.** `dwell` (boosted, as left), 320 windows of 250 ms each: 1 MHz over the neighbour 3
  windows reach -75 dBm, 3 MHz over it 13 windows reach -75 to -76; 6 MHz over it none (the
  strongest -94). Every other window's strongest reading is -115 to -117.
- [x] **[measured] And under the spectral scan's gain value.** `hist 870.6 870.7 100 65535
  0` (117.3 kHz, RadioLib's `0xCB`): 7 of 143 lines hold samples far over the floor's bin
  (-123 dBm), in two populations, about -71 to -83 and about -95 to -107 dBm.
- [ ] **[next] The same pair on the other two pictures**, and the proposal typed with
  `noboost`: `scope 863 876 250 0 1000 stepped noboost` and `scope 780 960 0 467 1000
  stepped noboost` are forty characters each.
- [ ] **[later: MeshCore] The repeater's own receiver runs boosted.** If the rise costs it
  anything beside a loud neighbour is not measured here: on its own channel the neighbour's
  packet is the signal.

## Session 17 (26 November, 18:47 CET): `noboost` on all three pictures

Five steps of 85 s, every `ack` as typed. A frame *holds the neighbour* when it reads -50
dBm or more on 869.618 MHz; a point is *raised* when its median in those frames stands 10 dB
or more over its median in the quiet frames.

- [x] **[confirmed] 2 MHz, `noboost`** (3 frames with the neighbour): the span beyond 0.3
  MHz reads -104.5 dBm, the skirt -94 at 0.3 MHz, -104 at 0.6, -113 at 0.9. As session 16.
- [x] **[measured] 13 MHz the plugin's way, boosted against `noboost`, in one session.**
  Boosted (4 frames): 199 of 250 points raised, -57 to -73 dBm from 4 MHz under the signal
  to 5 MHz over it. `noboost` (6 frames): 64 of 250 raised, -99 to -105 dBm from 1 MHz out
  on the upper side, and -87 to -91 on the lower side where the steady signals of 865 to
  868 MHz read -92 to -99 in the quiet frames too. The quiet floor: -112.5 boosted, -111.5
  `noboost`.
- [x] **[measured] 13 MHz `stepped noboost`** (9 frames): 53 of 250 points raised, all
  within 868.17 to 871.55 MHz; -97 and -86 dBm at half a MHz, -101 and -100 at one, the
  floor (-106 and below) from 2 MHz out. Quiet floor -114.
- [x] **[measured] 180 MHz `stepped noboost`** (8 frames): 7 of 386 points raised (17
  boosted in session 15); 816, 845, 888 and 912 MHz at the floor; quiet floor -107 (-108.5
  boosted). The quiet median still shows 864.6 to 867.9 MHz (-94.5 to -100) and 943.0
  (-101.5).
- [ ] **[Thomas to decide] So beside a loud neighbour a `scope` wants `noboost`, and it
  costs about 1 dB of floor.** Either the word is typed for such a site (and
  `stepped noboost` does not fit behind the proposal's spans: forty characters), or
  `scope` measures at the power-saving gain unless the line says `boost`.
