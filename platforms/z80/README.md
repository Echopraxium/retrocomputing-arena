# Z80 platform

| Folder | Content |
|---|---|
| [datasheets/](datasheets/) | Z80 CPU and Z80-family companion chips |
| [tools/](tools/) | `build.py` (z80asm + padding to a 32 KiB EEPROM image), `sim.py` (Z80 subset + 74HC595/MAX7219 model) |
| [builds/breadboard-v1](builds/breadboard-v1/) | the current breadboard computer |

```sh
python3 platforms/z80/tools/build.py platforms/z80/builds/breadboard-v1/firmware/max7219_panel/max7219_panel.asm
python3 platforms/z80/tools/sim.py   platforms/z80/builds/breadboard-v1/firmware/max7219_panel/max7219_panel.bin 200000
```

## Programming without RAM (breadboard-v1, until step Z3)

- **"Call" without a stack:** `LD IY,return` / `JP routine`; the routine ends with `JP (IY)`.
- **SP as a spare 16-bit counter:** `LD SP,nn`, `INC SP`, read it with `LD HL,0` / `ADD HL,SP`.
- **Alternate register set (EXX) as scratch space:** A is not swapped, so it carries values
  between the two sets.
- **Page-aligned table** (H' fixed, L' = index): `EXX / LD L,A / LD A,(HL) / EXX`.
- Serial out, MSB first: `RLCA` then `OUT (00h),A`; LSB first: `OUT (00h),A` then `RRCA`.
  Either way A is back to its value after 8 turns.
