# 10 — System Behaviour Report: what the CONVEYOR PLC does in real life

> Source: all 3,533 parsed rungs (`artifacts/llm-export/2026-12-29/parsed/LADDER-*.md`),
> the ASCII symbol export (`.EAS`), and the MSG map (`docs/07-msg-map.md`).
> This report is written from rung descriptions, symbol descriptions, and
> instruction structure — not from file names alone. Where a rung carries no
> comment and no symbol, the behaviour is stated as inferred from the
> instruction pattern and flagged `INFERRED`. Nothing here has been run
> live: it describes what the *saved* program does, per scan.

## 1. The plant in one paragraph

The PLC is the conveyor/dispatch controller for a Poly
production line (NILIT). Raw material lots are charged
into eleven (plus three finish) stage vessels 4.11.1–4.11.14,
weighed on scales, and — once a lot is ready — moved by
conveyor to one of a handful of destinations: the MSC
and MSD silos, the 4.14 dryer-feed tanks (1–16),
stations 15.1–15.3, the silo, or the VESLA pressure
vessels 7/8/9. The 4.14 tanks discharge to dryers
A/B/C/E/F/H/I; dryer product goes through the SKIN
chips tanks (4.16.1/2); VESLA vessels clean, pressurise
and discharge lots back to the 4.14 tanks, MSC/MSD or
the next stage. Every stage is a small state machine;
the PLC's job is to advance each lot only when the
previous stage, the destination valve, and the weight
checks all agree — and to stop, latch, and report when
they don't.

## 2. Scan architecture (the skeleton everything hangs on)

File 2 `DESTINAT` (423 rungs) runs first, every scan:

1. It reads the analog inputs for the 4.14 weight and
   the VESLA weights (`READING THE ANALOG INPUT OF
   4.14 WEIGHT`, `… OF WEIGHT VESLA`).
2. It resolves, for every 4.11 stage, **which line the
   stage's destination is connected to** (lines 1/2/3),
   **whether the destination is normal or abnormal**,
   and what the destination is (MSC, MSD, silo,
   4.14.1–4.4, 4.15, 15.1–15.3, VESLA). Each stage gets
   a set of "destination is X" / "destination is X
   (A.P)" — abnormal program — rungs.
3. At its last nine rungs it JSRs, in fixed order,
   into Files 3–11 (§3). No file runs except through
   this chain.

The philosophy is visible already: destination
knowledge is computed centrally before any stage logic
runs, and an "abnormal program" fallback exists per
stage ("the destination of 4.11.3 in abnormal program
… finished — replace to normal program").

## 3. The eleven (plus three) stages — the 4.11 state machine

Files 3 (`LINE`), 4 (`4_11_1_6`), and 5 (`4_11_7_11`)
implement one repeated pattern for stages 4.11.1–4.11.11,
with the same five steps named in the rung descriptions
and B3 flags (e.g. `4.11.4 WAIT FOR CONVEYOR`,
`4.11.4 IN CONVEYOR`, `4.11.4 IN FINISH AFTER CONV`):

| Step | Name (from B3 flags) | Meaning |
| --- | --- | --- |
| 1 | WAIT FOR CHARGE | Stage empty, waiting for the upstream charge to arrive |
| 2 | IN CHARGE | Material is being charged into the stage |
| 3 | WAIT FOR CONVEYOR | Charge complete; waiting for the conveyor/destination to be free |
| 4 | IN CONVEYOR | Lot is moving on the conveyor toward its destination |
| 5 | IN FINISH / END OF CONVEYOR | Lot has arrived; the stage is released ("4.11.7 step 5 — end of conveyor") |

Per stage the ladder also contains:

- **Acknowledge / stop-release / release-step rungs** —
  each stage must be acknowledged (`acknowlege for
  4.11.x`, B3:0/1–/15) before the next step may start
  ("4.11.3 can pass to the next step"). A stage that
  is stopped is released only by an explicit
  stop-release, not by the next scan.
- **Destination checks** — "check the destination of
  4.11.6: the destination of 4.11.6 is MSD" style rungs
  validate the lot's destination against the line it is
  connected to (Files 4–5).
- **Counters and timers** — CTU (×8 in File 4), TON
  delays and step-release delays keep the conveyor
  moving only at the programmed cadence.
- **Forced-next-stage flags** — "4.11.11 force next
  stage" and similar overrides exist for manual
  intervention, not for automatic sequencing.

File 6 (`4_14_4_16`, 477 rungs) runs the same idea for
the sixteen 4.14 tanks, plus the discharge paths:

- Tank select/discharge logic ("MSC - tank DISCHARGE",
  "4.14.16 discharge to dryer", "4.14.15 discharge to
  dryer"), with the DA-100 and DA-200 conveyors
  (`DA-100-DRY_1`, `DA-200-DRY_2`, `DA100-DRY_2`) as
  the physical transfer.
- Discharge destinations are the dryers **A, B, C, E,
  F, H, I** (B3:20/10–B3:21/0, "DISCHARGE 4.14 TO
  DRYER x") plus the MSC tank.
- A 4-way movable valve ("MSC - tank DISCHARGE
  CONVEYOR 4-WAY VALVE 4.14.1", "MSC - tank discharge
  to 4.14.16") routes each discharge; the MMI selects
  the direction per discharge line (B3:23/7–/8,
  "MMI Selector to Tanks 4.14.3 / 4.14.4-5").
- It also carries three of the ten MSGs (N12:220/231
  polling stage status from station 7, MG24:10 polling
  one MMI bit from station 011) — the 4.14 logic is
  the consumer of those polls.

## 4. Dryers and the Poly station

File 10 (`DRYERS`, 226 rungs) and File 12 (`DRY_PID`,
66 rungs) run the dryers:

- **File 12 DRY_PID** is pure temperature control:
  20 PID instructions ("TIC DRYER #1" and its
  siblings), with valve-timing rungs around them
  ("XV5015 close timer", "open timer"). Setpoints live
  in the F8 float file. Its call mechanism is not
  visible in the export — no `JSR 12` exists anywhere
  (see FDS §5.1); until that is resolved, treat the
  PID file as present-but-unproven.
- **File 10 DRYERS** reads the Poly station (DH+ 05)
  three times per cycle — MG24:5 (N7:420 ← N7:654),
  MG24:4 (N7:430 ← file 13:566), MG24:6 (N7:424 ←
  N7:205) — and its Hebrew rung comments (garbled in
  the export, "��") describe dryer operations keyed to
  those reads: dryer start/stop, discharge, and the
  DA-100/DA-200 conveyors. The exact dryer sequence
  must be re-read from the ladder in RSLogix 5 — the
  export's encoding loses those comments.
- Discharge itself is started/stopped from the MMI
  (B3:24/0–/1, "MSC Tank Discharge PB START/STOP
  (from MMI Screen DRYERS.drw)").

## 5. Skinning — the chips tanks 4.16.1 / 4.16.2

File 9 (`SKIN`, 231 rungs) controls the two chips
tanks and their pressure interlocks:

- Tank pressure is read from the MMI ("PSH 4.16.1",
  "PSL 4.16.1", "PSH 4.16.2", "PSL 4.16.2", "pressure
  high/low from MMI" — B3:102/105 and siblings).
- Valve XV4.162.1 may open only when pressure in
  4.16.2 is low; XV4.162.1 and XV4.162.2 may never
  open simultaneously; XV4.182.12 opens only after
  XV4.162.1 has closed (rung descriptions, verbatim).
- This is the only file besides File 6 that polls the
  outside world: it exchanges the COMTEA lot data
  (MG24:1 read 9 words N11:301 → N10:401 every
  T4:191 cycle; MG24:2 write 11 words N10:451 →
  N11:351 every T4:192 cycle). The K=1 comm-check
  words gate the write — the conveyor PLC trusts
  COMTEA only after the round trip.

## 6. VESLA 7, 8, 9 — pressure-vessel cleaning and discharge

File 11 (`VESLA7_8`, 480 rungs) is the largest area
file and the most structured. VESLA 7, 8 and 9 are
near-identical copies of one recipe (the file runs
VESLA-7, then VESLA-8, then VESLA-9 in sequence):

1. **Destination decode.** `EQU N11:1 (VESLA-7
   DESTINATION) 1..14` maps a destination code to a
   B3 path bit (B3/851–B3/877 for VESLA-7, B3/901+
   for VESLA-8, B3/1201+ for VESLA-9).
2. **Weight check.** The 4.11.12/13/14 scale
   (WT7110/WT8110/WT9110) is compared against a
   low-weight setpoint (N11:11 / N11:111 /
   N11:211, "LOW WEIGHT TO FINISH"); a low weight
   starts a 10-second delay before finish
   (T25:5 / T25:105 / T25:305).
3. **Three timed stages.** Stage 1 → stage 2 after
   60 s (T25:15), stage 2 → stage 3 after 60 s
   (T25:16), then a 60 s **cleaning** stage
   (T25:17). VESLA-9's stage 2/3 delays are likewise
   60 s. The rotary valve (M5207/M5208/M52.6) is
   started only after a "delay before start R.V"
   timer and an inlet-pressure check.
4. **Pressure interlocks.** Inlet (PT7150) and
   outlet (PT7145) pressures are compared against
   high/low setpoints (N11:14–18 for VESLA-7);
   "outlet pressure was dropped" / "inlet pressure
   was raised" timers (T25:21–23) latch fault bits
   (B3/886–B3/888) if the pressure does not move in
   the expected direction.
5. **Valve fault proving.** Every discharge valve
   (MSC MAB XSV-0378, MSD/DVB0377, 4.14.1–4.14.5
   MABs XZV0370–0374, 4.14.8 XVA0375) is driven with
   a close/open timer pair and proved against its
   position feedback (ZSL/ZS inputs, e.g. I:021/16);
   an unproved valve sets its fault bit
   (B3/948–B3/957, N7:133/0–/11).
6. **Alarm presentation.** Each fault becomes a
   named alarm in N7:131 (VESLA-7), N7:132
   (VESLA-8), N7:135 (VESLA-9): "DESTINATION IS
   COMPATIBLE", "THE CLEANING DID NOT SUCCEED",
   "HIGH OUTLET PRESSURE", "OUTLET PRESSURE DID
   NOT GO UP", "INLET PRESSURE DID NOT GO UP",
   "OUTLET VALVE FAULT", "ROTARY VALVE FAULT",
   "DESTINATION PATH NOT OK".

At the end of the file the three vessels' internal
state bits are combined into a shared output image
(B26/B50 words) that drives the common downstream
valves — the vessels share one physical discharge
manifold.

## 7. Alarms, MMI, and reporting

- **File 7 ALARM_MMI** (257 rungs) is the alarm
  engine: per-valve hand-mode handling (XV4.141.4
  through XV4.142.15, hand-mode request bits
  B3:24/2–/7), alarm latching, and the MMI image
  words (B3:105 MMI_WORD_7 and siblings). The
  operator interface itself — screens such as
  `con4_161.drw`, `DRYERS.drw`, `con4_1611.drw` —
  lives in the MMI, not in this program; the PLC
  exposes flags and reads pushbuttons back
  (B3:24/0 MSC discharge PB START).
- **File 8 REPORT** (112 rungs) computes lot
  reports: ADD/SUB/COP/MOV over N10/N11 data and
  two station-7 polls (N12:341, 40 words from
  file 34:181; N12:351, 7 words from file 12:390
  over 2A) whose local words N12:350/362 feed the
  arithmetic.
- **File 3 LINE** also carries the line-level
  "line is running" / line-stop flags (B3:121/4,
  "4.11.1 LINE IS RUNNING", "line stop") that gate
  the whole 4.11 chain.

## 8. Safety and fault philosophy (as the ladder expresses it)

- **Inhibit, don't just alarm.** Stage and transfer
  rungs are gated by XIO inhibits on the previous
  stage's state (e.g. N12:230/4 "4.11.5 IN CHARGE"
  inhibits a block of 4.14 output rungs).
- **Prove every valve.** Open/close commands are
  paired with position-feedback checks and timed
  fault latches; a valve that does not prove within
  its timer raises a named fault.
- **Pressure before motion.** VESLA stages and the
  SKIN interlocks will not open a valve against a
  high-pressure tank.
- **Latched, acknowledged alarms.** B3 stage flags
  and N7:13x alarm words latch until acknowledged;
  File 7's hand-mode bits let the operator override
  a valve only one at a time.
- **Abnormal-program fallback.** Every 4.11 stage
  has a normal and an abnormal-program destination
  path; finishing the abnormal program returns the
  stage to normal.

## 9. What is not proven by the rungs alone

- Dryer sequence detail in File 10 (Hebrew comments
  garbled by the export encoding).
- File 12 DRY_PID's call mechanism (no JSR 12).
- Station 7's device type (the four polls read
  B3/N7/file 34/file 12 words that look like a
  PLC-3/PLC-5 hybrid), station 011's identity, and
  the MMI hardware/vendor/comms path.
- Whether the saved program matches the running PLC
  (last saved 2026-09-12; no live comparison yet).

## 10. Access

The rungs themselves are at:

- `artifacts/llm-export/2026-12-29/parsed/LADDER-2-DESTINAT.md` … `LADDER-12-DRY_PID.md` — one file per program file, in original rung order, with resolved `[address | SYMBOL — description]` annotations where the ASCII export had a symbol.
- `artifacts/llm-export/2026-12-29/parsed/DATA.md` — all 35 data sections with initial values.
- `artifacts/llm-export/2026-12-29/parsed/CHASSIS.md` — slot-level I/O from the XML export.
- Raw sources: `/home/aeize/Documents/NILIT/DH Migrate/CONVEYOR.PC5` (18,081 lines, sha256 `06c480b2…d60`), `CONVEYOR.EAS`, `CONVEYOR.XML`.