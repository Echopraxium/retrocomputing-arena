"""Assemble a Z80 source with z80asm and pad it to a 32 KiB AT28C256 image.
Usage: python3 tools/build.py firmware/xxx/xxx.asm   -> firmware/xxx/xxx.bin
Requires z80asm (Debian/Ubuntu: apt install z80asm)."""
import os, subprocess, sys, tempfile

ROM_SIZE = 32768
src = sys.argv[1]
out = os.path.splitext(src)[0] + '.bin'
raw = os.path.join(tempfile.mkdtemp(), 'raw.bin')
subprocess.run(['z80asm', '-i', src, '-o', raw], check=True)
data = open(raw, 'rb').read()
if len(data) > ROM_SIZE:
    sys.exit(f'{src}: {len(data)} bytes, larger than the EEPROM')
open(out, 'wb').write(data + b'\xff' * (ROM_SIZE - len(data)))
print(f'{out}: {len(data)} bytes of code/data, padded to {ROM_SIZE}')
