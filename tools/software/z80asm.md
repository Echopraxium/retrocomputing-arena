# z80asm

Install on Debian/Ubuntu: `sudo apt install z80asm`.

```sh
z80asm -i prog.asm -o prog.raw -Llabels.txt
```

- `org` does **not** fill gaps in the output file: use `ds ADDRESS-$,0FFh` to pad up to a fixed address.
- `platforms/z80/tools/build.py` assembles and pads to 32 KiB in one step.
