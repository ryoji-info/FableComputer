# Notes of lane photon (PLAN8.md, amendment A4)

Subagent: Claude Opus 5.6 (as the system prompt names it). Folder made 2026-12-27 19:12:25 JST (it did not exist before; no
earlier sitting). Task: check the cloud record on a photonic read; arithmetic only; two processor threads; about 60 to 90 minutes.

## Log (times read from the PC's clock)

- 19:12:18 start. Folder of the record's programs, `cloud\part8-cloud-photonic-read`: NOT there (looked 19:12:25).
- Read in full: RULES8.md, PLAN8.md (with A4), PHOTONIC_READ_RECORD.md, RESULT_ROUND1.md, physics\REPORT.md, arch2\REPORT.md.
- pump\ has files (a lane at work or just ended): REPORT and FOR_THE_PAPER looked for, see below.
- 19:14 to 19:20 web reading for V1 (sources.md). nature.com answered 503; the full text of the main device paper came from the open text service of the
  U.S. National Library of Medicine. 19:19:38: the record's folder still absent.
- 19:21:47 V1 stored (v1_inputs.py, .json, .out).
- 19:25:12 V2 stored with hashes (v2_stored.sha256), BEFORE any program of the record was on this computer.
  **How the record's numbers arise** (found by trying 48 sets of assumptions against its four printed digits 9.5 / 14 and 114 / 112): 8 dBm in each of two slots for a whole
  slot of 14.49 ps ; slot loss 0.5 dB per um over 21.95 um ; one converter of 1.7 dB ; one of the two outputs (half of the light) ; 3.4 fF per 20 um of
  modulator, half of it on each strip ; the strip's action on the arms as in the cloud's own kinetic rows ; steady light and a detector that follows 1 THz
  (root 2) ; arms' own noise 1/12 and 1/8 of a count (Part VII's arithmetic, now replaced by lane physics' noise of hot arms).
- 19:27:25 V3 (v3_tap.py): light on a tap of 4 cells beside the electronic reader (arch2) and the pumped pair (pump\u4_table3.json of 19:16:36, its third form).
  FINDING: the record's "cannot" is about ONE slot. The unit has time (held weights): at 8 dBm per slot a read lasts 170 to 1,470 slots with 130 V um and 20 to
  180 with 40 V um. Then the arms' clock (0.2 % source) costs as much as the light.
- 19:28:36 V4 (v4_carry.py). The "1.6 to 2 fJ per bit" of the record is no link: charging energy of a modulator, and optical input energy of another device.
- 19:29:40 tests (t_photon.py): 21 of 21.
- Light that runs along the strip sees the integral of its voltage; no current leaves the open ends, so the strip's resistance drops out (network of 2,816
  pieces: 16 weights equal within 4e-12). So the record's last statement does not hit the record's own reader.

## Plan of the work

V1 inputs of the record (study's own; published with sources) -> V2 the arithmetic again with my own program (stored with its time
before the record's programs are opened, if they come) -> V3 a tap of 4 cells, three readers -> V4 decided reads on light -> V5 verdict.
- 19:35:08 x_extra.py: the record's 0.5 % (absorption) needs 2.0 units of density at about 700 K; both strips on every slot would give 1.26 times the phase at most.
- 19:36:09 lane pump finished (REPORT.md). Its Table 8 has the numbers I took from u4_table3.json (written 19:16:36, SHA-256 2B94D4B5...): readers only 0.297 / 0.733 J, pump 0.36 / 1.1 mJ, 448 / 1,350 J.
- 19:37:40 last look: folder part8-cloud-photonic-read present: False. If it comes later: V2 is stored with its hash (v2_stored.sha256), so the record's programs can be read and compared then;
  make_report.py takes a file compare_record.json (keys: sentence, rows) into the report. What to look at first: the light's time per read (a whole slot?), the factor for the
  detector (root 2?), 3.4 fF split over two strips?, the loss and capacitance that it gave to 40 V um, the two efficiencies from the wall (11.3 and 3.8 %), and the temperature behind its 0.5 %.
- Order of the programs: v1_inputs.py, v2_photonic.py, v3_tap.py, v4_carry.py, t_photon.py, x_extra.py, make_report.py. All run in seconds.
