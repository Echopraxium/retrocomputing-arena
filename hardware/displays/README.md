# Displays

| Part | Type | In hand | Used in | File |
|---|---|---|---|---|
| Kingbright SA03-11EWA | 7-segment 0.3", common anode, DIP-14 | ✅ | 74HC595 counter, MAX7219 panel | |
| SM420361K | 7-segment, common cathode | ✅ ×5 | alternative for the MAX7219 panel | |
| ST7789 TFT | SPI colour LCD | | later (with an ESP32) | |

## SA03-11EWA pinout (checked on the part)

Pins counted including the missing ones: left side 1–7 top to bottom, right side 8–14 bottom to top. Missing pins: 4, 5, 12.

| Pin | 1 | 2 | 3 | 6 | 7 | 8 | 9 | 10 | 11 | 13 | 14 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Signal | A | F | anode | NC | E | D | DP | C | G | B | anode |

Place the display across the breadboard centre gap, otherwise opposite pins are shorted.
