# NE555 timer

| Part | In hand | Used in | File |
|---|---|---|---|
| NE555 | ✅ | Z80 clock (astable) | |

## Astable clock used in breadboard-v1

R1 = 1 kΩ, R2 = 10 kΩ potentiometer, 100 nF on pin 5 (CV). Output (pin 3) is buffered by a 74HC14 before the Z80 CLK input.

| Timing capacitor | Frequency range | Use |
|---|---|---|
| 100 µF | ~0.7–15 Hz | single-stepping |
| 10 µF | ~7–150 Hz | LEDs / 74HC595 counter |
| 100 nF | ~0.7–15 kHz | MAX7219 panel |

If the timing capacitor is disconnected, the 555 runs very fast and LEDs look steadily lit.
