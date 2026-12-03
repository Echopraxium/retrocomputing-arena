# Retrocomputing Arena — Roadmap

**Author:** Echopraxium (Michel) · **Product Owner:** Michel · **Workflow:** `docs/reboot-kit/RA_Workflow.md`

> *Build the machine brick by brick. Never skip a step.* A step starts only when the step
> below has passed both gates: the **simulation gate** (Claude: firmware assembled and
> simulated, schematic netlist checked) and the **bench gate** (Michel: the real circuit
> shows the expected result).

## Current status — Z80 `breadboard-v1`

| Step | State |
|---|---|
| Z0 — Clock, Z80, EEPROM | ✅ validated 2026-11-27 (program runs from the AT28C256, /HALT high, A0–A3 LEDs active) |
| Z1 — Output port: 74HC595 + one 7-segment display | ⏳ **in progress** — wiring list ready, `counter_hex_595.bin` already in the EEPROM |
| Z2 — MAX7219 address/data panel | — board soldered (ISET, caps and bus left); firmware ready and simulated |
| Z3 — 32 KiB RAM | — |
| Z4 — Clean I/O decoding | — |
| Z5 — ROM monitor | — |
| Z6 — Serial console | — |
| Z7 — Mass storage and CP/M boot | — |

## Next action & open points

*Updated at the end of each session — the first thing a new conversation reads after the
status table.*

**Next action (2026-12-03): wire and test Z1.** Follow `WIRING.md` § *Z1*, one chip at a
time (74AHC125, then 74HC595, then the display), with the off-power checks before the first
power-up. Expected: 0 → F in a loop, ~1.7 s per digit with the 10 µF timing capacitor.

**Open points**
1. Z1 status to confirm with Michel at the start of the next session: wired? tested? result?
2. Oscilloscope model: **DSO153P** (stated 2026-12-03) or the FNIRSI DSO-510 considered earlier
   — fix `tools/hardware/oscilloscope.md`.
3. To order before Z4: **74HC138, 74HC574, 74HC32**; recommended: an 8-channel USB logic
   analyser (~10 €).

---

## Steps

### Z0 — Clock, Z80, EEPROM ✅
NE555 astable → 74HC14 → Z80 CLK; pull-ups; reset; A0–A3 LEDs; AT28C256 on /MREQ and /RD.
Details: `WIRING.md` § *Z0*.

### Z1 — Output port: 74HC595 + one display ⏳
`OUT (00h),A` shifts D0 into the 595 (SRCLK), `OUT (01h),A` latches (RCLK). Decoding by A0
only: a 74AHC125 gates /IORQ, 10 kΩ pull-ups make it an OR gate.
**Accept when:** 0 → F loops on the SA03-11EWA, every segment correct.

### Z2 — MAX7219 panel (4 address digits + 2 data digits)
Finish the board (ISET 33 kΩ, 10 µF + 100 nF), chain it after the 595 (QH' → DIN, same CLK
and LOAD strobes: no extra chip). Program `max7219_panel.bin`; timing capacitor 100 nF.
**Accept when:** ~2 s display test (all segments on), then `0000 31`, `0001 00`, `0002 00`,
`0003 D9`… matching the EEPROM content.

### Z3 — 32 KiB RAM (HM62256 at 8000h–FFFFh)
Decoding by A15. Unlocks the stack, CALL/RET and variables.
**Accept when:** a test program writes and reads back RAM patterns and shows pass/fail on the
panel; a CALL/RET test runs.

### Z4 — Clean I/O decoding
74HC138 (ports), 74HC574 (latched output port, later the ROM-disable bit), 74HC32.
**Accept when:** the 595/MAX7219 port and a latched port work on separate addresses.

### Z5 — ROM monitor (MPF-1 / KIM-1 style)
Panel + hex keypad (74HC165 input): examine/modify memory, run.

### Z6 — Serial console
68B50 ACIA or Z80 SIO + 5 V TTL USB-serial adapter. Load programs as Intel HEX from the PC
instead of reprogramming the EEPROM.

### Z7 — Mass storage and boot (BIOS / CP/M style)
The ROM holds a **monitor and a boot loader**; under CP/M the "BIOS" is the hardware layer
loaded into RAM.
- Prerequisites: RAM at 0000h for CP/M 2.2 → ROM disabled by a port bit (74HC574/74HC32),
  and 64 KiB of RAM (2 × 62256 or one 628128).
- Storage: **CompactFlash in 8-bit IDE mode** (5 V, simplest, as the RC2014) or **SD card
  over bit-banged SPI** (3.3 V: a 74AHC125 powered at 3.3 V is the level shifter).
- Boot: read sector 0 into RAM, jump to it, load the OS, disable the ROM.

## Backlog (recorded, not planned)

- ESP32 + ST7789 TFT display.
- "Transputer" idea: several Z80s cooperating.
- Freeze validated stages on soldered boards or a PCB (modular, RC2014-style bus).
- A 6502 platform (6532 RIOT and Micro-KIM parts in hand). **Dump the KM28C64A Micro-KIM
  EEPROM before any reuse.**
- Live bus monitor (an external microcontroller sampling the bus; the MAX7219 panel only
  shows what the software sends).

---

<sub>Prepared with the assistance of Claude AI, used as a tool under the author's direction.</sub>
