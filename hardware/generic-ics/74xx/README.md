# 74xx logic

| Part | Function | In hand | Used in | Notes | File |
|---|---|---|---|---|---|
| 74HC14 | 6 × Schmitt-trigger inverter | ✅ | Z80 clock buffer, A0 inverter | tie unused inputs to GND | |
| 74AHC125 | 4 × tri-state buffer | ✅ | I/O strobes | buffer + 10 kΩ pull-up = OR gate; powered at 3.3 V it is also a 5 V → 3.3 V level shifter (SD card) | |
| 74HC595 | 8-bit shift register + output latch | ✅ ×2 | output port | QH' (pin 9) chains to the next register | |
| 74HC164 | 8-bit serial-in shift register | ✅ | | | |
| 74HC165 | 8-bit parallel-in shift register | ✅ | | keypad / input port | |
| 74HC4016 | 4 × analog switch | ✅ | | | |
| 74HC138 | 3-to-8 decoder | to order | I/O and memory decoding | | |
| 74HC574 | 8 × D flip-flop | to order | output port, ROM-disable bit | | |
| 74HC32 | 4 × 2-input OR | to order | decoding | | |
