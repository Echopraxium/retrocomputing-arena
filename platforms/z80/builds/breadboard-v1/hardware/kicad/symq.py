import re,sys
L='/usr/share/kicad/symbols/'
def block(text,start):
    d=0
    for k in range(start,len(text)):
        if text[k]=='(': d+=1
        elif text[k]==')':
            d-=1
            if d==0: return text[start:k+1]
def get(lib,name):
    t=open(L+lib+'.kicad_sym').read()
    i=t.find('(symbol "%s"'%name)
    return block(t,i)
if __name__=='__main__':
    for spec in sys.argv[1:]:
        lib,n=spec.split(':'); b=get(lib,n)
        e=re.search(r'\(extends "([^"]+)"',b)
        print('==',spec,'extends',e.group(1) if e else None)
        for m in re.finditer(r'\(symbol "[^"]*_(\d+)_(\d+)"',b): print(' unit',m.group(1),m.group(2),end=';')
        print()
        for m in re.finditer(r'\(pin (\w+) (\w+)\s+\(at ([-\d.]+) ([-\d.]+) (\d+)\).*?\(name "([^"]*)".*?\(number "([^"]*)"',b,re.S):
            print('  ',m.group(7),m.group(6),m.group(3),m.group(4),m.group(5))
