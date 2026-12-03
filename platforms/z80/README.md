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
