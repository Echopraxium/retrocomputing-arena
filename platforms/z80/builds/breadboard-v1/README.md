# Z80 breadboard computer — breadboard-v1

Step-by-step build of a Z80 computer on breadboards. Pin-by-pin wiring: [`docs/WIRING.md`](docs/WIRING.md). Status and next action: [`/docs/ROADMAP.md`](../../../../docs/ROADMAP.md). This page is the quick reference.

## Status

| Stage | State |
|---|---|
| Clock: NE555 → 74HC14 → Z80 CLK (pin 6) | ✅ validated |
| Z80 + AT28C256 EEPROM (/CE ← /MREQ, /OE ← /RD, /WE → +5 V) | ✅ validated |
| Output port: 74AHC125 + 74HC595 + SA03-11EWA | ⏳ to wire |
| MAX7219 panel chained after the 595 | ⏳ board soldered, ISET/caps/bus to finish |

## I/O map (current)

| Instruction | Effect |
|---|---|
| `OUT (00h),A` | SRCLK pulse: shifts D0 into the 595 (and the MAX7219 when chained) |
| `OUT (01h),A` | RCLK/LOAD pulse: latches the 595 (and the MAX7219) |

Only A0 is decoded: the 74AHC125 gates /IORQ onto SRCLK when A0 = 0 and onto RCLK when A0 = 1; 10 kΩ pull-ups keep both lines high otherwise.

## Firmware

| Program | What it does | Clock capacitor |
|---|---|---|
| `firmware/counter_hex_595` | 0..F on one 7-segment display, ~1.7 s per digit | 10 µF |
| `firmware/max7219_panel` | display test, then shows `AAAA DD` for each EEPROM address | 100 nF |

No RAM yet, so the code avoids the stack: subroutines return through `JP (IY)`, SP is used as a spare 16-bit counter, and the alternate register set is used as scratch space.

```sh
sudo apt install z80asm
python3 ../../tools/build.py firmware/max7219_panel/max7219_panel.asm   # -> .bin (32 KiB)
python3 ../../tools/sim.py   firmware/max7219_panel/max7219_panel.bin 200000
```

Program the `.bin` with the XGecu T48 / Xgpro: device *AT28C256*, binary file, offset 0.

## Schematic

`hardware/kicad/z80_breadboard/` is a KiCad 7 project (PDF export included). It is generated from a connection table:

```sh
cd hardware/kicad
python3 gen.py            # writes z80_breadboard/z80_breadboard.kicad_sch
python3 check_netlist.py  # exports the netlist with kicad-cli and compares it to the table
```

The SA03-11EWA symbol lives in the project library `z80.kicad_sym`. The 74AHC125 uses KiCad's 74LS125 symbol (same pinout).

## Parts

Datasheets and pinouts: [Z80 family](../../datasheets/), [74xx](../../../../hardware/generic-ics/74xx/), [NE555](../../../../hardware/generic-ics/555/), [memories](../../../../hardware/memories/), [displays](../../../../hardware/displays/), [MAX7219](../../../../hardware/drivers/). Tools: [`/tools`](../../../../tools/).
