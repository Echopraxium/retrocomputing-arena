# Retrocomputing Arena

A hands-on prototyping arena for experimenting with classic microprocessors (like the Z80) and building homebrew retrocomputers from scratch.

## 🚀 Current project: [Z80 breadboard computer](platforms/z80/builds/breadboard-v1/)

A Z80 computer built step by step on breadboards, from a 555 clock up to (eventually) a CP/M-capable machine booting from mass storage. Every step is validated on real hardware before moving on.

| | |
|---|---|
| **CPU** | Zilog Z84C0008PEG (CMOS, static: runs from 0 Hz to 8 MHz) |
| **Clock** | NE555 astable, adjustable (from ~1 Hz single-stepping to ~15 kHz) |
| **ROM** | AT28C256 EEPROM, 32 KiB at 0000h–7FFFh |
| **RAM** | none yet (HM62256, 32 KiB at 8000h–FFFFh, is the next memory step) |
| **Output** | 74HC595 + 7-segment display; MAX7219 address/data panel |
| **Tools** | z80asm, XGecu T48, KiCad, a small Python Z80 simulator |

## 📂 Repository structure

The arena is organised so that other processors can join the Z80 later.

```
retrocomputing-arena/
├── platforms/                 one folder per CPU family
│   └── z80/
│       ├── datasheets/
│       │   ├── cpu/           Z84C00
│       │   └── companions/    PIO, CTC, SIO, DMA (Z80 family)
│       ├── tools/             build.py (z80asm + padding), sim.py (simulator)
│       └── builds/
│           └── breadboard-v1/ firmware, KiCad schematic, build notes
├── hardware/                  chips shared by all platforms
│   ├── generic-ics/
│   │   ├── 74xx/              74HC14, 74AHC125, 74HC595, 74HC138...
│   │   └── 555/               NE555
│   ├── memories/              AT28C256, HM62256...
│   ├── displays/              SA03-11EWA, SM420361K, ST7789
│   ├── drivers/               MAX7219, ULN2803A, PCF8574
│   └── peripherals/           68B50 ACIA, 6532 RIOT...
├── tools/                     how the tools are set up and used
│   ├── hardware/              XGecu T48, logic analyser, oscilloscope, multimeter
│   └── software/              z80asm, KiCad
├── docs/
│   ├── ROADMAP.md             steps, current status, next action
│   └── reboot-kit/            Claude project corpus (smart prompt, router, workflow, file tree)
└── cli_tools/                 ra_generate_filetree.py
```

Full path map: [`docs/reboot-kit/RA_FileTree.md`](docs/reboot-kit/RA_FileTree.md) (generated). How the work is run: [`docs/reboot-kit/RA_Workflow.md`](docs/reboot-kit/RA_Workflow.md).

Each folder has a README that doubles as an index: datasheet PDFs go next to it.

## 🛠️ Roadmap

See [`docs/ROADMAP.md`](docs/ROADMAP.md) for the status, the next action and the acceptance criteria of each step.

- [x] Z0 — Power, NE555 clock, Z80 running code from the AT28C256 EEPROM
- [ ] Z1 — Output port: 74HC595 + one 7-segment display (0..F counter)
- [ ] Z2 — MAX7219 panel: 4-digit address + 2-digit data
- [ ] Z3 — 32 KiB RAM (HM62256) → stack, CALL/RET
- [ ] Z4 — Clean I/O decoding (74HC138 / 74HC574 / 74HC32)
- [ ] Z5 — ROM monitor (MPF-1 / KIM-1 style, hex keypad)
- [ ] Z6 — Serial console (68B50 ACIA or Z80 SIO + USB-serial adapter)
- [ ] Z7 — Mass storage (CompactFlash IDE or SD over SPI) and CP/M boot

## License

See [LICENSE](LICENSE).

---

<sub>Prepared with the assistance of Claude AI, used as a tool under the author's direction.</sub>
