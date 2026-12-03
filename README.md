# Retrocomputing Arena

A hands-on prototyping arena for experimenting with classic microprocessors (like the Z80) and building homebrew retrocomputers from scratch.

## 🚀 Current project: [Z80 breadboard computer](z80-breadboard/)

A Z80 computer built step by step on breadboards, from a 555 clock up to (eventually) a CP/M-capable machine booting from mass storage. Every step is validated on real hardware before moving on.

| | |
|---|---|
| **CPU** | Zilog Z84C0008PEG (CMOS, static: runs from 0 Hz to 8 MHz) |
| **Clock** | NE555 astable, adjustable (from ~1 Hz single-stepping to ~15 kHz) |
| **ROM** | AT28C256 EEPROM, 32 KiB at 0000h–7FFFh |
| **RAM** | none yet (HM62256, 32 KiB at 8000h–FFFFh, is the next memory step) |
| **Output** | 74HC595 + 7-segment display; MAX7219 address/data panel |
| **Tools** | z80asm (assembler), XGecu T48 (EEPROM programmer), KiCad (schematics), a small Python Z80 simulator |

## 📂 Repository structure

```
retrocomputing-arena/
└── z80-breadboard/
    ├── firmware/          Z80 assembly sources + 32 KiB EEPROM images
    │   ├── counter_hex_595/   0..F counter on one 7-segment display
    │   └── max7219_panel/     memory viewer on the MAX7219 panel
    ├── hardware/kicad/    KiCad 7 project + Python generator and netlist check
    ├── tools/             build.py (assemble + pad), sim.py (Z80 + 595/MAX7219 model)
    └── docs/              build notes and hand-over documents (French)
```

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
