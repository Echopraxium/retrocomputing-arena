"""Tiny Z80 emulator (only the instructions used so far) + hardware model of the
chain D0 -> 74HC595 -> QH' -> MAX7219 driving the transposed 6-digit panel.

Usage: python3 tools/sim.py firmware/xxx/xxx.bin <max_cycles>
Unknown opcodes stop the run: add them to the dispatch below when needed."""
import sys

mem = bytearray(open(sys.argv[1], 'rb').read()) + bytearray(0x8000)  # no RAM yet: reads above 7FFFh return 00
PAT = [0x3F,0x06,0x5B,0x4F,0x66,0x6D,0x7D,0x07,0x7F,0x6F,0x77,0x7C,0x39,0x5E,0x79,0x71]
R = dict(A=0,B=0,C=0,D=0,E=0,H=0,L=0)
ALT = dict(B=0,C=0,D=0,E=0,H=0,L=0)
Z = Cf = 0
pc = sp = iy = 0
cyc = 0
sr595 = 0; latch595 = 0xFF; srmax = 0; maxreg = {}
frames = []; events = []

def hl(): return (R['H'] << 8) | R['L']
def rd16(a): return mem[a] | (mem[a+1] << 8)
def s8(v): return v - 256 if v > 127 else v

def out(port, a):
    global sr595, latch595, srmax
    if port & 1 == 0:          # SRCLK + CLK: same rising edge
        qh = (sr595 >> 7) & 1  # QH' BEFORE the shift (what the MAX samples)
        srmax = ((srmax << 1) | qh) & 0xFFFF
        sr595 = ((sr595 << 1) | (a & 1)) & 0xFF   # QA=bit0 ... QH=bit7
    else:                      # RCLK + LOAD
        latch595 = sr595
        reg, val = srmax >> 8, srmax & 0xFF
        maxreg[reg] = val
        events.append((cyc, reg, val))
        if reg == 8: frames.append((cyc, dict(maxreg)))

REG8 = {0x78:'B',0x79:'C',0x7A:'D',0x7B:'E',0x7C:'H',0x7D:'L'}
LDRA = {0x47:'B',0x4F:'C',0x57:'D',0x5F:'E',0x67:'H',0x6F:'L'}
steps = 0
while cyc < int(sys.argv[2]):
    op = mem[pc]; steps += 1
    if op == 0x31: sp = rd16(pc+1); pc += 3; cyc += 10
    elif op == 0xD9:
        for k in 'BCDEHL': R[k], ALT[k] = ALT[k], R[k]
        pc += 1; cyc += 4
    elif op in (0x06,0x0E,0x16,0x26,0x3E):
        R[{0x06:'B',0x0E:'C',0x16:'D',0x26:'H',0x3E:'A'}[op]] = mem[pc+1]; pc += 2; cyc += 7
    elif op == 0xFD and mem[pc+1] == 0x21: iy = rd16(pc+2); pc += 4; cyc += 14
    elif op == 0xFD and mem[pc+1] == 0xE9: pc = iy; cyc += 8
    elif op == 0xC3: pc = rd16(pc+1); cyc += 10
    elif op == 0x01: R['C'], R['B'] = mem[pc+1], mem[pc+2]; pc += 3; cyc += 10
    elif op == 0x21: R['L'], R['H'] = mem[pc+1], mem[pc+2]; pc += 3; cyc += 10
    elif op == 0x0B:
        v = (((R['B'] << 8) | R['C']) - 1) & 0xFFFF; R['B'], R['C'] = v >> 8, v & 0xFF; pc += 1; cyc += 6
    elif op in REG8: R['A'] = R[REG8[op]]; pc += 1; cyc += 4
    elif op in LDRA: R[LDRA[op]] = R['A']; pc += 1; cyc += 4
    elif op == 0xB1: R['A'] |= R['C']; Z = R['A'] == 0; Cf = 0; pc += 1; cyc += 4
    elif op == 0xAF: R['A'] = 0; Z = 1; Cf = 0; pc += 1; cyc += 4
    elif op == 0x20:
        if not Z: pc = pc + 2 + s8(mem[pc+1]); cyc += 12
        else: pc += 2; cyc += 7
    elif op == 0x10:
        R['B'] = (R['B'] - 1) & 0xFF
        if R['B']: pc = pc + 2 + s8(mem[pc+1]); cyc += 13
        else: pc += 2; cyc += 8
    elif op == 0x7E: R['A'] = mem[hl()]; pc += 1; cyc += 7
    elif op == 0x23: v = (hl() + 1) & 0xFFFF; R['H'], R['L'] = v >> 8, v & 0xFF; pc += 1; cyc += 6
    elif op == 0x39:
        v = hl() + sp; Cf = v > 0xFFFF; v &= 0xFFFF; R['H'], R['L'] = v >> 8, v & 0xFF; pc += 1; cyc += 11
    elif op == 0x33: sp = (sp + 1) & 0xFFFF; pc += 1; cyc += 6
    elif op == 0x0F: Cf = R['A'] & 1; R['A'] = (R['A'] >> 1) | (Cf << 7); pc += 1; cyc += 4
    elif op == 0x07: Cf = R['A'] >> 7; R['A'] = ((R['A'] << 1) & 0xFF) | Cf; pc += 1; cyc += 4
    elif op == 0x17: c = R['A'] >> 7; R['A'] = ((R['A'] << 1) & 0xFF) | Cf; Cf = c; pc += 1; cyc += 4
    elif op == 0xE6: R['A'] &= mem[pc+1]; Z = R['A'] == 0; Cf = 0; pc += 2; cyc += 7
    elif op == 0xFE: v = R['A'] - mem[pc+1]; Z = (v & 0xFF) == 0; Cf = v < 0; pc += 2; cyc += 7
    elif op == 0x0C: R['C'] = (R['C'] + 1) & 0xFF; Z = R['C'] == 0; pc += 1; cyc += 4
    elif op == 0xCB and 0x38 <= mem[pc+1] <= 0x3D:
        k = 'BCDEHL'[mem[pc+1] - 0x38]; Cf = R[k] & 1; R[k] >>= 1; Z = R[k] == 0; pc += 2; cyc += 8
    elif op == 0xD3: out(mem[pc+1], R['A']); pc += 2; cyc += 11
    else: sys.exit(f"unsupported opcode {op:02X} at {pc:04X}")

def panel(regs):
    """Rebuild the 6 digits shown on the panel (transposed wiring)."""
    s = ''
    for i in range(6):
        p = 0
        for seg in range(8):
            if regs.get(seg + 1, 0) >> (6 - i) & 1: p |= 1 << seg
        s += '0123456789ABCDEF'[PAT.index(p)] if p in PAT else f'[{p:02X}]'
    return s[:4] + ' ' + s[4:]

print("Init writes:", [(f"{r:02X}", f"{v:02X}", c) for c, r, v in events[:6]])
print(f"Latched 595 byte: {latch595:02X} (FF = display off)")
for c, regs in frames[:12]:
    print(f"cycle {c:7d}  ->  panel: {panel(regs)}   (memory: {mem[int(panel(regs)[:4],16)]:02X})")
if len(frames) > 1:
    print("cycles per address:", frames[1][0] - frames[0][0])
