# Drivers and I/O expanders

| Part | Function | In hand | Used in | Notes | File |
|---|---|---|---|---|---|
| MAX7219CNG | 8-digit LED driver, serial | ✅ | address/data panel | shifts on every CLK rising edge regardless of LOAD, so it can be chained after a 74HC595; ISET 33 kΩ ≈ 20 mA peak per segment; common-anode displays need the *transposed* wiring | |
| ULN2803A | 8 × Darlington sink | ✅ | | | |
| PCF8574P | I²C 8-bit I/O expander | ✅ | | | |
