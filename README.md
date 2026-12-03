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
└── tools/                     how the tools are set up and used
    ├── hardware/              XGecu T48, logic analyser, oscilloscope, multimeter
    └── software/              z80asm, KiCad
```

Each folder has a README that doubles as an index: datasheet PDFs go next to it.

## 🛠️ Roadmap

- [x] Power supply (MB102) and breadboard validated
- [x] NE555 clock, buffered by a 74HC14
- [x] Z80 free-running, then running code from the AT28C256 EEPROM (address LEDs, /HALT check)
- [ ] Output port: 74HC595 + one 7-segment display (0..F counter)
- [ ] MAX7219 panel: 4-digit address + 2-digit data
- [ ] 32 KiB RAM (HM62256) → stack, CALL/RET
- [ ] Clean I/O decoding (74HC138 / 74HC574 / 74HC32)
- [ ] ROM monitor (MPF-1 / KIM-1 style, hex keypad)
- [ ] Serial console (68B50 ACIA or Z80 SIO + USB-serial adapter)
- [ ] Mass storage (CompactFlash IDE or SD over SPI) and CP/M boot

## License

See [LICENSE](LICENSE).
