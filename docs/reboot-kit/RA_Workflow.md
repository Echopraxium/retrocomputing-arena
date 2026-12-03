# Retrocomputing Arena — Project Workflow

**Author:** Echopraxium (Michel)
**What this guide is:** how to run the Claude project that builds the retrocomputers of this
repository — the one-time setup, then the per-step loop. Priorities live in
`docs/ROADMAP.md`; the validated circuit in each build's `docs/WIRING.md`.

---

## 1. Roles

| Role | Who | Responsibility |
|---|---|---|
| **Product Owner & builder** | **Michel** | Decides *what* is built and *when*; wires the bench; runs the bench gate. Nothing is closed without him. |
| **Designer & advisor** | **Claude** | Prepares the current step: wiring lists, firmware, schematic, checks; advises on sequencing and on what can go wrong. Suggestions are welcome — proposed, never built without acceptance. |

Michel is new to digital electronics but an experienced developer (JS, Python, F#):
explain the hardware, not the programming.

**A step is closed only when both gates pass:**

1. **Simulation gate (Claude, before delivery)** — every Z80 program is assembled
   (`z80asm`) and run in `platforms/z80/tools/sim.py` with the hardware model; every
   schematic change is checked with `check_netlist.py` (netlist exported by `kicad-cli`
   = connection table).
2. **Bench gate (Michel)** — the real circuit shows the expected result.

---

## 2. One-time setup

1. **Clone:** `git clone https://github.com/Echopraxium/retrocomputing-arena.git`
2. **Claude project:** create the project, put the fetch directive in its custom
   instructions, load the four resident files and enable web fetch — exact content in
   `RA_ReferenceCorpus_Bootstrap.md` (*Minimal project corpus*).

---

## 3. The per-step loop

1. **Locate** the request in `docs/ROADMAP.md`. A later step or a backlog idea → recorded
   there, not built. Never skip a step.
2. **State the expected result** on the bench (what lights, what reads where) — the
   acceptance criterion.
3. **Prepare the minimum:** wiring list pin by pin (one chip at a time), firmware,
   schematic update.
4. **Pass the simulation gate** (§1).
5. **Deliver** git patches (`git am`; on Windows cmd pass full file names) with the
   delivery report:
   done · left out · files changed · checks run (assembly, simulation, netlist) ·
   **off-power checks** · expected bench result · proposals (not built).
6. **Bench gate** (Michel). Then update `docs/ROADMAP.md` (status, *Next action*) and, if
   the circuit changed, `WIRING.md`.
7. After structural changes, regenerate `RA_FileTree.md`
   (`python cli_tools/ra_generate_filetree.py`) and reload it into the project.

---

## 4. Bench rules (learned the hard way)

- Check off-power before every power-up: continuity of each new wire, no short between
  +5 V and GND, every +5 V / GND pin really tied. Black probe always on a known-good GND.
- Breadboard rails are cut in the middle; 4-pin buttons: use the diagonal pins.
- One hole off is enough to break everything (offset LED, resistor outside its row, a
  display not straddling the centre gap → opposite pins shorted).
- A chip with no VCC still "works" badly, powered through its input protection diodes.
- Timing capacitor disconnected → the 555 runs very fast and LEDs look steadily lit.
- A LED fitted the wrong way round is common: long leg on the signal side.
- EEPROM images are 32 768 bytes padded with FF; XGecu T48 / Xgpro: device *AT28C256*,
  binary, offset 0, chip at the top of the ZIF40.

---

<sub>Prepared with the assistance of Claude AI, used as a tool under the author's direction.</sub>
