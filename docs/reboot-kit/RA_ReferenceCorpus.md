# Retrocomputing Arena — Reference Corpus (Router)

**Author:** Echopraxium (Michel)

> **A router, not a content store.** It maps *where authority lives* so that live facts are
> read from HEAD, never recited. Companion: **`RA_ReferenceCorpus_Bootstrap.md`**.

## How to read HEAD

- Raw CDN: `https://raw.githubusercontent.com/Echopraxium/retrocomputing-arena/main/<path>`
- Exact committed content: `git show HEAD:<path>` in a fresh clone.
- The GitHub API is rate-limited — prefer the raw CDN or a clone.

## Governance (★ = authority)

| Concern | Path |
|---|---|
| Roadmap — steps, current status, next action, backlog | `docs/ROADMAP.md` ★ |
| Workflow — roles, gates, per-step loop, bench rules | `docs/reboot-kit/RA_Workflow.md` ★ |

## Z80 — breadboard-v1

| Concern | Path |
|---|---|
| Validated wiring, pin by pin (Z0, Z1, Z2) | `platforms/z80/builds/breadboard-v1/docs/WIRING.md` ★ |
| Build overview, I/O map | `platforms/z80/builds/breadboard-v1/README.md` |
| Firmware sources | `platforms/z80/builds/breadboard-v1/firmware/*/*.asm` ★ |
| KiCad project (generated) + PDF | `platforms/z80/builds/breadboard-v1/hardware/kicad/z80_breadboard/` |
| Schematic connection table / netlist check | `platforms/z80/builds/breadboard-v1/hardware/kicad/gen.py` ★, `check_netlist.py` |
| Build snapshot of 2026-11-27 (historical) | `platforms/z80/builds/breadboard-v1/docs/recap_2026-11-27_fr.md` |
| Programming without RAM, build and simulation | `platforms/z80/README.md`, `platforms/z80/tools/` |
| Z80 and companion datasheets | `platforms/z80/datasheets/` |

## Shared parts and tools

| Concern | Path |
|---|---|
| 74xx, NE555, memories, displays (SA03-11EWA pinout), drivers (MAX7219), peripherals | `hardware/` |
| Hardware tools (XGecu T48, logic analyser, oscilloscope, multimeter) | `tools/hardware/` |
| Software tools (z80asm, KiCad) | `tools/software/` |

## Reboot-kit

| Purpose | Path |
|---|---|
| Session loader | `docs/reboot-kit/RA_SmartPrompt.md` |
| Invariants & conventions | `docs/reboot-kit/RA_ReferenceCorpus_Bootstrap.md` |
| This router | `docs/reboot-kit/RA_ReferenceCorpus.md` |
| Workflow | `docs/reboot-kit/RA_Workflow.md` |
| Repo path map (generated on every push) | `docs/reboot-kit/RA_FileTree.md` |
| File-tree generator | `cli_tools/ra_generate_filetree.py` |
| GitHub Action that runs it | `.github/workflows/filetree.yml` |

---

<sub>Prepared with the assistance of Claude AI, used as a tool under the author's direction.</sub>
