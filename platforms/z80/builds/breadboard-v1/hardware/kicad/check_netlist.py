"""Check that the netlist exported by KiCad matches the connection table of gen.py.
Usage: python3 gen.py && python3 check_netlist.py   (requires kicad-cli)"""
import collections, json, os, subprocess, sys, tempfile
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
SCH = os.path.join(HERE, 'z80_breadboard', 'z80_breadboard.kicad_sch')
xml = os.path.join(tempfile.mkdtemp(), 'net.xml')
subprocess.run(['kicad-cli', 'sch', 'export', 'netlist', '--format', 'kicadxml', '-o', xml, SCH],
               check=True, capture_output=True)

want = {}
for ref, unit, lid, nets in json.load(open(os.path.join(HERE, 'placed.json'))):
    if ref.startswith('#'):
        continue
    for pin, net in nets.items():
        want[(ref, pin)] = (net[0] if isinstance(net, list) else net).lstrip('=')

got = {}
for net in ET.parse(xml).find('nets'):
    for node in net.findall('node'):
        if not node.get('ref').startswith('#'):
            got[(node.get('ref'), node.get('pin'))] = net.get('name')

errors, groups = [], {}
for key, net in want.items():
    g = got.get(key)
    if g is None:
        errors.append(f'missing pin {key}')
    elif net == 'NC':
        if not g.startswith('unconnected'):
            errors.append(f'NC pin {key} is connected to {g}')
    else:
        groups.setdefault(net, set()).add(g)
inverse = collections.defaultdict(set)
for net, kicad_nets in groups.items():
    if len(kicad_nets) != 1:
        errors.append(f'net {net} split into {kicad_nets}')
    for g in kicad_nets:
        inverse[g].add(net)
errors += [f'nets merged: {s}' for s in inverse.values() if len(s) > 1]
errors += [f'unexpected pin {k}' for k in set(got) - set(want)]

print(f'{len(want)} pins, {len(groups)} nets, {len(errors)} error(s)')
for e in errors:
    print('  ' + e)
sys.exit(1 if errors else 0)
