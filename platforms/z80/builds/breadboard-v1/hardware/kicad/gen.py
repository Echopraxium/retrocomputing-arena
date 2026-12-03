"""KiCad 7 schematic generator for the Z80 breadboard computer.
Usage: python3 gen.py   (then: python3 check_netlist.py)

Generateur du schema KiCad 7 de l'ordinateur Z80 (etat du 27/11/2026 + section 3).
Chaque broche recoit un court fil + une etiquette de reseau (ou un symbole
d'alimentation, ou un drapeau de non-connexion)."""
import math, os, re, uuid, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from symq import get, block

U = lambda: str(uuid.uuid4())
ROOT = U()
PROJECT = 'z80_breadboard'

# ----------------------------------------------------------------- symboles
LIBS = {
    'CPU:Z80CPU': ('CPU', 'Z80CPU'), 'Memory_EEPROM:28C256': ('Memory_EEPROM', '28C256'),
    'Timer:NE555P': ('Timer', 'NE555P'), '74xx:74HC14': ('74xx', '74HC14'),
    '74xx:74LS125': ('74xx', '74LS125'), '74xx:74HC595': ('74xx', '74HC595'),
    'Device:R': ('Device', 'R'), 'Device:C': ('Device', 'C'),
    'Device:C_Polarized': ('Device', 'C_Polarized'), 'Device:LED': ('Device', 'LED'),
    'Device:R_Potentiometer': ('Device', 'R_Potentiometer'), 'Switch:SW_Push': ('Switch', 'SW_Push'),
    'Connector_Generic:Conn_01x02': ('Connector_Generic', 'Conn_01x02'),
    'Connector:TestPoint': ('Connector', 'TestPoint'),
    'power:+5V': ('power', '+5V'), 'power:GND': ('power', 'GND'), 'power:PWR_FLAG': ('power', 'PWR_FLAG'),
}

SA03 = '''(symbol "SA03-11EWA" (pin_names (offset 1.016)) (in_bom yes) (on_board yes)
  (property "Reference" "DS" (at 0 13.97 0) (effects (font (size 1.27 1.27))))
  (property "Value" "SA03-11EWA" (at 0 -13.97 0) (effects (font (size 1.27 1.27))))
  (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
  (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
  (property "ki_description" "Kingbright 7 segments 0.3in, anode commune, DIP-14 (broches 4,5,12 absentes)" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
  (symbol "SA03-11EWA_0_1"
    (rectangle (start -6.35 11.43) (end 6.35 -11.43) (stroke (width 0.254) (type default)) (fill (type background)))
    (polyline (pts (xy -1.27 5.08) (xy 2.54 5.08)) (stroke (width 0.381) (type default)) (fill (type none)))
    (polyline (pts (xy -1.27 0) (xy 2.54 0)) (stroke (width 0.381) (type default)) (fill (type none)))
    (polyline (pts (xy -1.27 -5.08) (xy 2.54 -5.08)) (stroke (width 0.381) (type default)) (fill (type none)))
    (polyline (pts (xy -1.27 5.08) (xy -1.27 -5.08)) (stroke (width 0.381) (type default)) (fill (type none)))
    (polyline (pts (xy 2.54 5.08) (xy 2.54 -5.08)) (stroke (width 0.381) (type default)) (fill (type none)))
    (circle (center 3.81 -5.08) (radius 0.381) (stroke (width 0) (type default)) (fill (type outline)))
  )
  (symbol "SA03-11EWA_1_1"
''' + ''.join(
    f'    (pin input line (at -8.89 {y} 0) (length 2.54) (name "{n}" (effects (font (size 1.27 1.27)))) (number "{num}" (effects (font (size 1.27 1.27)))))\n'
    for num, n, y in [('1','A',8.89),('13','B',6.35),('10','C',3.81),('8','D',1.27),('7','E',-1.27),('2','F',-3.81),('11','G',-6.35),('9','DP',-8.89)]
) + '''    (pin power_in line (at -1.27 13.97 270) (length 2.54) (name "CA" (effects (font (size 1.27 1.27)))) (number "3" (effects (font (size 1.27 1.27)))))
    (pin passive line (at 1.27 13.97 270) (length 2.54) (name "CA" (effects (font (size 1.27 1.27)))) (number "14" (effects (font (size 1.27 1.27)))))
    (pin no_connect line (at 8.89 0 180) (length 2.54) (name "NC" (effects (font (size 1.27 1.27)))) (number "6" (effects (font (size 1.27 1.27)))))
  )
)'''

libtext, pininfo, libprops = {}, {}, {}
def load(lib_id, text, shortname):
    libtext[lib_id] = text.replace(f'(symbol "{shortname}"', f'(symbol "{lib_id}"', 1)
    pins = []
    # sous-symboles NAME_unit_style
    for m in re.finditer(r'\(symbol "%s_(\d+)_(\d+)"' % re.escape(shortname), text):
        sub = block(text, m.start())
        for p in re.finditer(r'\(pin (\w+) (\w+)\s+\(at ([-\d.]+) ([-\d.]+) (\d+)\).*?\(number "([^"]*)"', sub, re.S):
            pins.append(dict(unit=int(m.group(1)), num=p.group(6), x=float(p.group(3)),
                             y=float(p.group(4)), a=int(p.group(5)), etype=p.group(1)))
    pininfo[lib_id] = pins
    libprops[lib_id] = {k: (float(x), float(y)) for k, x, y in
                        re.findall(r'\(property "(Reference|Value)" "[^"]*" \(at ([-\d.]+) ([-\d.]+)', text)}
for lid, (lib, n) in LIBS.items():
    load(lid, get(lib, n), n)
load('z80:SA03-11EWA', SA03, 'SA03-11EWA')

# ----------------------------------------------------------------- dessin
items = []
pwr_n = [0]

def tr(x0, y0, rot, px, py):
    r = math.radians(rot)
    qx = px * math.cos(r) - py * math.sin(r)
    qy = px * math.sin(r) + py * math.cos(r)
    return round(x0 + qx, 2), round(y0 - qy, 2)

def eff(size=1.27, hide=False, just=None):
    j = f' (justify {just})' if just else ''
    return f'(effects (font (size {size} {size})){j}{" hide" if hide else ""})'

def power_sym(kind, x, y, rot):
    pwr_n[0] += 1
    ref = f'#{"FLG" if kind == "PWR_FLAG" else "PWR"}{pwr_n[0]:03d}'
    lid = f'power:{kind}'
    val = kind
    vy = 3.81 if kind != 'GND' else -3.81
    vx, vyy = tr(x, y, rot, 0, vy)
    items.append(f'''  (symbol (lib_id "{lid}") (at {x} {y} {rot}) (unit 1) (in_bom yes) (on_board yes) (dnp no) (uuid {U()})
    (property "Reference" "{ref}" (at {x} {y} 0) {eff(hide=True)})
    (property "Value" "{val}" (at {vx} {vyy} {90 if rot in (90, 270) else 0}) {eff()})
    (property "Footprint" "" (at {x} {y} 0) {eff(hide=True)})
    (property "Datasheet" "" (at {x} {y} 0) {eff(hide=True)})
    (pin "1" (uuid {U()}))
    (instances (project "{PROJECT}" (path "/{ROOT}" (reference "{ref}") (unit 1)))))''')

# orientation du symbole d'alim selon la direction sortante (dx,dy ecran)
PROT = {'+5V': {(0, -1): 0, (-1, 0): 90, (0, 1): 180, (1, 0): 270},
        'GND': {(0, 1): 0, (1, 0): 90, (0, -1): 180, (-1, 0): 270}}
LROT = {(1, 0): 0, (0, -1): 90, (-1, 0): 180, (0, 1): 270}

placed = []   # (ref, unit, lib_id, {pin: net})
def part(ref, lid, x, y, nets, value=None, unit=1, rot=0, fp='', stub=2.54):
    pins = [p for p in pininfo[lid] if p['unit'] in (0, unit)]
    nums = {p['num'] for p in pins}
    assert set(nets) == nums, f'{ref}/{unit}: attendu {sorted(nums)} recu {sorted(nets)}'
    value = value or lid.split(':')[1]
    pr = libprops[lid]
    rx, ry = tr(x, y, rot, *pr.get('Reference', (0, 5)))
    vx, vy = tr(x, y, rot, *pr.get('Value', (0, -5)))
    rj = vj = None
    if lid.startswith('Device:'):
        if rot in (90, 180, 270):
            d = {'Device:LED': 3.6, 'Device:R_Potentiometer': 5.5}.get(lid, 2.8)
            rx, ry, vx, vy = x, y - d, x, y + d + 0.8
        else:
            rx, ry, vx, vy, rj, vj = x + 2.2, y - 0.6, x + 2.2, y + 1.9, 'left', 'left'
            if lid == 'Device:R_Potentiometer': rx = vx = x - 2.2; rj = vj = 'right'
    fa = 90 if rot in (90, 270) else 0
    pinlines = ''.join(f'    (pin "{p["num"]}" (uuid {U()}))\n' for p in pins)
    items.append(f'''  (symbol (lib_id "{lid}") (at {x} {y} {rot}) (unit {unit}) (in_bom yes) (on_board yes) (dnp no) (uuid {U()})
    (property "Reference" "{ref}" (at {rx} {ry} {fa}) {eff(just=rj, hide=ref.startswith('#'))})
    (property "Value" "{value}" (at {vx} {vy} {fa}) {eff(just=vj)})
    (property "Footprint" "{fp}" (at {x} {y} 0) {eff(hide=True)})
    (property "Datasheet" "~" (at {x} {y} 0) {eff(hide=True)})
{pinlines}    (instances (project "{PROJECT}" (path "/{ROOT}" (reference "{ref}") (unit {unit})))))''')
    placed.append((ref, unit, lid, nets))
    for p in pins:
        net = nets[p['num']]
        st = stub
        if isinstance(net, tuple): net, st = net
        if net.startswith('='): continue          # liaison directe dessinee a part
        ex, ey = tr(x, y, rot, p['x'], p['y'])
        ang = (p['a'] + rot) % 360
        # direction sortante (ecran) = oppose de l'angle de la broche
        dx = -round(math.cos(math.radians(ang))); dy = round(math.sin(math.radians(ang)))
        if net == 'NC':
            items.append(f'  (no_connect (at {ex} {ey}) (uuid {U()}))'); continue
        sx, sy = round(ex + dx * st, 2), round(ey + dy * st, 2)
        items.append(f'  (wire (pts (xy {ex} {ey}) (xy {sx} {sy})) (stroke (width 0) (type default)) (uuid {U()}))')
        if net in ('+5V', 'GND'):
            power_sym(net, sx, sy, PROT[net][(dx, dy)])
        else:
            items.append(f'  (label "{net}" (at {sx} {sy} {LROT[(dx, dy)]}) {eff(just="left bottom" if LROT[(dx,dy)] in (0,90) else "right bottom")} (uuid {U()}))')

def wire(x1, y1, x2, y2):
    items.append(f'  (wire (pts (xy {x1} {y1}) (xy {x2} {y2})) (stroke (width 0) (type default)) (uuid {U()}))')

def text(s, x, y, size=1.8):
    s = s.replace('"', '\\"')
    items.append(f'  (text "{s}" (at {x} {y} 0) {eff(size, just="left bottom")} (uuid {U()}))')

FP_R = 'Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal'
FP_C = 'Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P5.00mm'
FP_LED = 'LED_THT:LED_D5.0mm'
DIP = lambda n, w: f'Package_DIP:DIP-{n}_W{w}mm'
R = lambda ref, x, y, a, b, v, rot=90: part(ref, 'Device:R', x, y, {'1': a, '2': b}, v, rot=rot, fp=FP_R)
C = lambda ref, x, y, a, b, v='100nF': part(ref, 'Device:C', x, y, {'1': a, '2': b}, v, fp=FP_C)
LED = lambda ref, x, y, an, k, v: part(ref, 'Device:LED', x, y, {'2': an, '1': k}, v, rot=180, fp=FP_LED)

# ===================== 1. Alimentation (MB102) ========================
text('ALIMENTATION — module MB102 (USB, ~5,2 V)', 20, 22, 2.2)
text('Rails de breadboard coupés au milieu : cavaliers rouge/bleu', 20, 27, 1.5)
part('J1', 'Connector_Generic:Conn_01x02', 40, 40, {'1': '+5V', '2': ('GND', 10.16)}, 'MB102 5V', rot=180,
     fp='Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical')
part('#FLG01', 'power:PWR_FLAG', 60, 45, {'1': '+5V'}, 'PWR_FLAG', rot=180, stub=2.54)
part('#FLG02', 'power:PWR_FLAG', 72, 45, {'1': 'GND'}, 'PWR_FLAG', rot=180, stub=2.54)

# ===================== 2. Horloge 555 + 74HC14 ========================
text('HORLOGE — NE555 astable', 20, 62, 2.2)
text('C1 = 10 µF : ~7–150 Hz | 100 µF : ~0,7–15 Hz (pas à pas) | 100 nF : ~0,7–15 kHz (test MAX7219)', 20, 67, 1.5)
part('U1', 'Timer:NE555P', 50, 95, {'1': 'GND', '2': 'TR_THR', '3': 'CLK_555', '4': '+5V', '5': 'CV',
     '6': 'TR_THR', '7': 'DIS', '8': '+5V'}, 'NE555', fp=DIP(8, 7.62))
R('R1', 100, 80, '+5V', 'DIS', '1k')
part('RV1', 'Device:R_Potentiometer', 100, 95, {'1': 'DIS', '2': '=TR_THR', '3': 'TR_THR'}, '10k', rot=90,
     fp='Potentiometer_THT:Potentiometer_Piher_PT-10-V10_Vertical')
wire(100, 91.19, 103.81, 91.19); wire(103.81, 91.19, 103.81, 95)
part('C1', 'Device:C_Polarized', 100, 110, {'1': 'TR_THR', '2': 'GND'}, '10uF', rot=90,
     fp='Capacitor_THT:CP_Radial_D5.0mm_P2.00mm')
part('C2', 'Device:C', 30, 116, {'1': 'CV', '2': 'GND'}, '100nF', rot=90, fp=FP_C)
part('U2', '74xx:74HC14', 140, 90, {'1': 'CLK_555', '2': 'CLK'}, '74HC14', unit=1, fp=DIP(14, 7.62))
R('R2', 135, 110, 'CLK', '=LED_CLK', '1k')
LED('D1', 145.16, 110, '=LED_CLK', 'GND', 'bleue')
wire(138.81, 110, 141.35, 110)
text('Sortie 555 (3) → 74HC14 (1→2) → CLK Z80 (6)', 125, 125, 1.5)

# ===================== 3. Reset + rappels ============================
text('RESET et RAPPELS au +5 V', 20, 140, 2.2)
text('Reset : maintenir ≥ 3 cycles d\'horloge | bouton 4 pattes : en diagonale', 20, 145, 1.5)
R('R3', 35, 160, '+5V', '~{INT}', '10k', rot=0)
R('R4', 55, 160, '+5V', '~{NMI}', '10k', rot=0)
R('R5', 75, 160, '+5V', '~{WAIT}', '10k', rot=0)
R('R6', 95, 160, '+5V', '~{BUSRQ}', '10k', rot=0)
R('R7', 115, 160, '+5V', '~{RESET}', '10k', rot=0)
part('SW1', 'Switch:SW_Push', 120, 185, {'1': '~{RESET}', '2': 'GND'}, 'RESET',
     fp='Button_Switch_THT:SW_PUSH_6mm')
part('TP1', 'Connector:TestPoint', 60, 190, {'1': '~{HALT}'}, '~{HALT}', fp='TestPoint:TestPoint_Pad_D1.5mm')
text('/HALT : 5 V = programme en cours, 0 V = HALT', 40, 200, 1.5)

# ===================== 4. Z80 =========================================
text('CPU — Zilog Z84C0008PEG (CMOS statique)', 175, 22, 2.2)
z = {'1': 'A11', '2': 'A12', '3': 'A13', '4': 'A14', '5': 'NC', '6': 'CLK', '7': 'D4', '8': 'D3', '9': 'D5',
     '10': 'D6', '11': '+5V', '12': 'D2', '13': 'D7', '14': 'D0', '15': 'D1', '16': '~{INT}', '17': '~{NMI}',
     '18': '~{HALT}', '19': '~{MREQ}', '20': '~{IORQ}', '21': '~{RD}', '22': 'NC', '23': 'NC', '24': '~{WAIT}',
     '25': '~{BUSRQ}', '26': '~{RESET}', '27': 'NC', '28': 'NC', '29': 'GND'}
z.update({str(30 + i): f'A{i}' for i in range(11)})
part('U3', 'CPU:Z80CPU', 200, 80, z, 'Z84C0008PEG', fp=DIP(40, 15.24))
C('C3', 235, 40, '+5V', 'GND')
text('A15 (5) libre : futur décodage RAM 8000h–FFFFh', 175, 130, 1.5)

# ===================== 5. EEPROM ======================================
text('ROM — AT28C256-15PU (0000h–7FFFh)', 260, 22, 2.2)
e = {'10': 'A0', '9': 'A1', '8': 'A2', '7': 'A3', '6': 'A4', '5': 'A5', '4': 'A6', '3': 'A7', '25': 'A8',
     '24': 'A9', '21': 'A10', '23': 'A11', '2': 'A12', '26': 'A13', '1': 'A14',
     '11': 'D0', '12': 'D1', '13': 'D2', '15': 'D3', '16': 'D4', '17': 'D5', '18': 'D6', '19': 'D7',
     '20': '~{MREQ}', '22': '~{RD}', '27': '+5V', '28': '+5V', '14': 'GND'}
part('U4', 'Memory_EEPROM:28C256', 290, 75, e, 'AT28C256', fp=DIP(28, 15.24))
C('C4', 320, 40, '+5V', 'GND')
text('Programmée avec XGecu T48 / Xgpro (binaire, offset 0)', 260, 112, 1.5)

# ===================== 6. LED témoins A0–A3 ===========================
text('TÉMOINS A0–A3', 345, 22, 2.2)
for i in range(4):
    y = 40 + i * 14
    LED(f'D{2+i}', 360, y, f'A{i}', f'=LED_A{i}', f'A{i}')
    R(f'R{8+i}', 370.16, y, f'=LED_A{i}', 'GND', '1k')
    wire(363.81, y, 366.35, y)

# ===================== 7. Port de sortie (section 3) ==================
text('PORT DE SORTIE — OUT (00h) = décalage (SRCLK), OUT (01h) = verrouillage (RCLK)', 175, 150, 2.2)
text('74AHC125 + rappel 10 kΩ = porte OU : Y = /IORQ seulement quand /OE = 0', 175, 155, 1.5)
part('U5', '74xx:74LS125', 195, 175, {'1': 'A0', '2': '~{IORQ}', '3': 'SRCLK'}, '74AHC125', unit=1, fp=DIP(14, 7.62))
part('U5', '74xx:74LS125', 195, 205, {'4': '~{A0}', '5': '~{IORQ}', '6': 'RCLK'}, '74AHC125', unit=2, fp=DIP(14, 7.62))
part('U2', '74xx:74HC14', 160, 222, {'3': 'A0', '4': '~{A0}'}, '74HC14', unit=2, fp=DIP(14, 7.62))
R('R12', 220, 165, '+5V', 'SRCLK', '10k', rot=0)
R('R13', 220, 195, '+5V', 'RCLK', '10k', rot=0)
q = {'14': 'D0', '11': 'SRCLK', '12': 'RCLK', '13': 'GND', '10': '+5V', '16': '+5V', '8': 'GND', '9': 'NC',
     '15': 'QA', '1': 'QB', '2': 'QC', '3': 'QD', '4': 'QE', '5': 'QF', '6': 'QG', '7': 'QH'}
part('U6', '74xx:74HC595', 260, 205, q, '74HC595', fp=DIP(16, 7.62))
C('C6', 245, 235, '+5V', 'GND')
text("QH' (9) : futur DIN du MAX7219", 268, 226, 1.5)
segs = [('QH', 'SEG_A'), ('QG', 'SEG_B'), ('QF', 'SEG_C'), ('QE', 'SEG_D'),
        ('QD', 'SEG_E'), ('QC', 'SEG_F'), ('QB', 'SEG_G'), ('QA', 'SEG_DP')]
for i, (qq, s) in enumerate(segs):
    R(f'R{14+i}', 305, 172 + i * 10, qq, s, '1k')
part('DS1', 'z80:SA03-11EWA', 360, 205, {'1': 'SEG_A', '13': 'SEG_B', '10': 'SEG_C', '8': 'SEG_D', '7': 'SEG_E',
     '2': 'SEG_F', '11': 'SEG_G', '9': 'SEG_DP', '3': '+5V', '14': ('+5V', 8.89), '6': 'NC'}, 'SA03-11EWA')
text('Anode commune : 0 = segment allumé', 340, 230, 1.5)

# ===================== 8. Portes inutilisées + alimentations ==========
text('PORTES INUTILISÉES et ALIMENTATIONS', 20, 222, 2.2)
for k, (u, i, o) in enumerate([(3, '5', '6'), (4, '9', '8'), (5, '11', '10'), (6, '13', '12')]):
    part('U2', '74xx:74HC14', 30 + k * 25, 240, {i: 'GND', o: 'NC'}, '74HC14', unit=u, fp=DIP(14, 7.62))
part('U5', '74xx:74LS125', 30, 265, {'10': '+5V', '9': 'GND', '8': 'NC'}, '74AHC125', unit=3, fp=DIP(14, 7.62))
part('U5', '74xx:74LS125', 55, 265, {'13': '+5V', '12': 'GND', '11': 'NC'}, '74AHC125', unit=4, fp=DIP(14, 7.62))
part('U2', '74xx:74HC14', 90, 268, {'14': '+5V', '7': 'GND'}, '74HC14', unit=7, fp=DIP(14, 7.62))
part('U5', '74xx:74LS125', 110, 268, {'14': '+5V', '7': 'GND'}, '74AHC125', unit=5, fp=DIP(14, 7.62))
C('C5', 130, 268, '+5V', 'GND')
text('C3, C4, C5, C6 : 100 nF au plus près de chaque circuit', 145, 270, 1.5)

# ----------------------------------------------------------------- écriture
out = f'''(kicad_sch (version 20230121) (generator eeschema)
  (uuid {ROOT})
  (paper "A3")
  (title_block (title "Ordinateur Z80 from scratch — prototype breadboard") (date "2026-11-29") (rev "1")
    (comment 1 "Z80 + AT28C256 + horloge 555 + port de sortie 74HC595 / Kingbright")
    (comment 2 "Michel (Echopraxium)"))
  (lib_symbols
{chr(10).join(libtext.values())}
  )
{chr(10).join(items)}
  (sheet_instances (path "/" (page "1")))
)
'''
open(os.path.join(HERE, PROJECT, f'{PROJECT}.kicad_sch'), 'w').write(out)
import json
json.dump(placed, open(os.path.join(HERE, 'placed.json'), 'w'))
print('ok', len(items), 'elements')
