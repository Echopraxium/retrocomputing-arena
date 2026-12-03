# breadboard-v1 — Wiring (pin by pin)

Authority for the physical circuit. Each section says whether it is **validated on the
bench** or **to wire**. The KiCad schematic (`hardware/kicad/`) is generated from the same
connections; when they disagree, this file and Michel's bench win, and `gen.py` is fixed.

Pin numbers: `Z80 n` = Z80 pin n. The Z80 pin n faces pin 41 − n.

---

## Z0 — Power, clock, Z80, EEPROM — ✅ validated 2026-11-27

### Power
MB102 module on USB (~5.2 V). The breadboard rails are **cut in the middle**: red/blue
jumpers join the two halves.

### Clock
- NE555 astable: R1 = 1 kΩ, 10 kΩ potentiometer, 100 nF (104) on pin 5.
- Timing capacitor: **10 µF** now (~7–150 Hz) · 100 µF (~0.7–15 Hz, single-stepping) ·
  100 nF (~0.7–15 kHz, needed by the MAX7219 panel).
- 555 pin 3 → 74HC14 pin 1, pin 2 → **Z80 6 (CLK)** + blue LED through 1 kΩ.
- Unused 74HC14 inputs → GND.

### Z80 (Zilog Z84C0008PEG)
- Z80 11 → +5 V, Z80 29 → GND, 100 nF decoupling.
- 10 kΩ pull-ups to +5 V: Z80 16 (/INT), 17 (/NMI), 24 (/WAIT), 25 (/BUSREQ).
- Z80 26 (/RESET): 10 kΩ to +5 V + push button to GND (use the **diagonal** pins of the
  4-pin button). Hold reset for ≥ 3 clock cycles.
- LEDs on A0–A3 (Z80 30–33), 1 kΩ each, long leg on the Z80 side.
- Z80 18 (/HALT) as a witness: 5 V = program running, 0 V = HALT (wrong bytes read).
- Unused: Z80 5 (A15), 22 (/WR), 23 (/BUSACK), 27 (/M1), 28 (/RFSH).

### EEPROM AT28C256-15PU
| Signal | EEPROM ← Z80 |
|---|---|
| A0–A7 | 10←30, 9←31, 8←32, 7←33, 6←34, 5←35, 4←36, 3←37 |
| A8–A14 | 25←38, 24←39, 21←40, 23←1, 2←2, 26←3, 1←4 |
| D0–D7 | 11↔14, 12↔15, 13↔12, 15↔8, 16↔7, 17↔9, 18↔10, 19↔13 |
| Control | /CE 20 ← /MREQ 19 · /OE 22 ← /RD 21 · /WE 27 → +5 V |
| Power | 28 → +5 V · 14 → GND · 100 nF |

Current EEPROM content: `firmware/counter_hex_595/counter_hex_595.bin`.

---

## Z1 — Output port: 74HC595 + one display — ⏳ to wire

`OUT (00h),A` → SRCLK pulse (shifts D0 into the 595). `OUT (01h),A` → RCLK pulse (latch).
The 74AHC125 + 10 kΩ pull-up acts as an OR gate: Y follows /IORQ only while /OE = 0,
otherwise the pull-up keeps it high, so there is no false edge.

### 74AHC125 (100 nF between 14 and 7)
1. Z80 20 (/IORQ) → 125 pin 2, bridge 2 → 5
2. Z80 30 (A0) → 125 pin 1
3. Z80 30 (A0) → 74HC14 pin 3 — **remove the wire tying that input to GND first**
4. 74HC14 pin 4 (/A0) → 125 pin 4
5. 125 pin 3 → 595 pin 11 (SRCLK), + 10 kΩ to +5 V
6. 125 pin 6 → 595 pin 12 (RCLK), + 10 kΩ to +5 V
7. 125: 14 → +5 V · 7 → GND · 10 and 13 → +5 V · 9 and 12 → GND

### 74HC595 (100 nF between 16 and 8)
SER 14 ← Z80 14 (D0) · /OE 13 → GND · /SRCLR 10 → +5 V · 16 → +5 V · 8 → GND ·
QH' 9 free (future MAX7219 DIN).

### Kingbright SA03-11EWA (common anode)
Across the centre gap. Anode 14 → +5 V. Each output through 1 kΩ to its segment:

| 595 | QH 7 | QG 6 | QF 5 | QE 4 | QD 3 | QC 2 | QB 1 | QA 15 |
|---|---|---|---|---|---|---|---|---|
| Segment (pin) | A (1) | B (13) | C (10) | D (8) | E (7) | F (2) | G (11) | DP (9) |

**Expected:** 0 → F in a loop, ~1.7 s per digit at the fastest setting (266 cycles per digit).

---

## Z2 — MAX7219 panel — board soldered, to finish

- Board: 6 Kingbright (4 address + 2 data), MAX7219CNG (pin 1 bottom left), 5-pin header
  GND, +5 V, DIN, CLK, LOAD.
- Done: GND (pins 4 and 9), +5 V (pin 19). **Left:** ISET 33 kΩ between 18 and 19
  (~20 mA peak per segment), 10 µF + 100 nF close to pin 19, the bus.
- **Transposed mode** (common anode):
  - anodes → SEG outputs: display 1→14, 2→16, 3→20, 4→23, 5→21, 6→15;
  - segment bus → DIG outputs: A→2 (DIG0), B→11 (DIG1), C→6 (DIG2), D→7 (DIG3),
    E→3 (DIG4), F→10 (DIG5), G→5 (DIG6), DP→8 (DIG7);
  - so register k (1..8) = segment k−1; in the byte, bit 6 = display 1 … bit 1 = display 6.
- **Connection, no extra chip:** chain after the 595 (the MAX7219 shifts on every CLK rising
  edge whatever LOAD does): 595 QH' 9 → DIN 1 · 125 pin 3 → CLK 13 · 125 pin 6 → LOAD 12.
  One write = 24 bits: 16 for the MAX (MSB first), then 8 for the 595 (LSB first).
- Timing capacitor: **100 nF**.
- Diagnosis: nothing lit during the display test → power, ISET or DIN/CLK/LOAD; one segment
  wrong everywhere → a DIG line; one whole display dark → its SEG (anode) line.
- Alternative: 5 common-cathode SM420361K displays (normal mode, no transposition).

---

<sub>Prepared with the assistance of Claude AI, used as a tool under the author's direction.</sub>
