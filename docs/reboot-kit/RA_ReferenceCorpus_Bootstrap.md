# Retrocomputing Arena — Reference Corpus (Bootstrap)

> Minimal orientation file. If this is the only Retrocomputing Arena document in context, it
> is enough to avoid silent mistakes. Where things live: **`RA_ReferenceCorpus.md`** (the
> router). What to build and when: **`docs/ROADMAP.md`** on HEAD.

---

## What the Retrocomputing Arena is

A hands-on arena for building homebrew retrocomputers from scratch, one validated step at a
time. Current build: a **Z80 computer on breadboards** (`platforms/z80/builds/breadboard-v1`):
Zilog Z84C0008PEG, NE555 clock, AT28C256 EEPROM, no RAM yet, output through a 74HC595 and a
MAX7219 panel. Other CPUs may join later under `platforms/`.

---

## How work is governed

- **Roles.** Michel is the **Product Owner and builder** (scope, priority, bench). Claude
  **designs and advises** (wiring lists, firmware, schematic, checks). Suggestions are
  welcome — **proposed, never built** without acceptance.
- **No step skipping.** Build only the current roadmap step.
- **Two gates** close a step: the **simulation gate** (assembled + simulated firmware,
  checked netlist) and Michel's **bench gate**.
- **No RAM yet** on breadboard-v1: no CALL / PUSH / RET (tricks in `platforms/z80/README.md`).

---

## Minimal project corpus (Claude project setup)

**A — Project custom instructions:**

```
This is a Retrocomputing Arena project. At the very start of every conversation, before anything else:
1. Fetch https://raw.githubusercontent.com/Echopraxium/retrocomputing-arena/main/docs/reboot-kit/RA_SmartPrompt.md
   and follow it as your session loader (it names the corpus to read and the authority rule).
2. Governing rule: HEAD is the only authority — read wiring/firmware/structure facts from HEAD or the
   resident corpus, never from memory.
```

**B — Resident in Project Knowledge (one file):** `RA_ReferenceCorpus_Bootstrap.md` (this
file) — the offline fallback. Nothing else: **lazy loading** (`RA_Workflow.md` §3 bis).
The Smart Prompt fetches the roadmap, the file tree and the workflow at session start; the
rest is read from HEAD on demand. `RA_FileTree.md` never drifts: the GitHub Action
`.github/workflows/filetree.yml` regenerates it on every push.

**C — Enable web fetch**, so everything is read from HEAD. This is the single unavoidable
dependency.

---

## Conventions

- Code and docs in **English**; conversation in **French**.
- Credits: author and copyright holder **Echopraxium**. Claude AI is mentioned discreetly, as
  a tool, in a small closing line of documents ("Prepared with the assistance of Claude AI,
  used as a tool under the author's direction"). It is never an author or a GitHub
  contributor: commits are authored by Echopraxium, with **no** `Co-Authored-By` trailer.
- Changes delivered as **git patches** (`git am`), built on the current HEAD; they never
  edit `RA_FileTree.md` (owned by the GitHub Action). Michel runs `git pull` before `git am`.
- EEPROM images: 32 768 bytes, padded with FF, rebuilt by `platforms/z80/tools/build.py`.

## Verification toolchain (Claude's environment)

- `sudo apt-get install z80asm` — `org` does not fill gaps: use `ds ADDRESS-$,0FFh`.
- `platforms/z80/tools/sim.py` — home-made emulator (Z80 subset + 74HC595/MAX7219 model);
  add opcodes when needed. (Installing the pip `z80` package was refused in the sandbox.)
- `sudo apt-get install kicad kicad-symbols` (7.0.11): `kicad-cli sch export netlist|pdf`
  work, no command-line ERC in v7; `pdftoppm` to look at the PDF.

## HEAD is the only authority

The committed content on `main` is the sole source of truth for live files. Never trust
memory, stale uploads or project-knowledge copies for the current wiring or structure.

- Raw CDN: `https://raw.githubusercontent.com/Echopraxium/retrocomputing-arena/main/<path>`
- Refresh a clone: `git pull` (always before applying a patch: the Action may have pushed
  a new `RA_FileTree.md`)

---

<sub>Prepared with the assistance of Claude AI, used as a tool under the author's direction.</sub>
