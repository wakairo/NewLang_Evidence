import see,json,subprocess,re
T=see.T;P=[x for x in open('/tmp/ptr17.txt').read().split()];D={}
for f in P:
    a=see.build(T+f,'nat/pa','0',see.old);open('nat/p.nl','w').write('struct Unrelated { value: u8 } '+open(T+f).read());b=see.build('nat/p.nl','nat/pb','30',see.new)
    a=[(c,see.canon(o,'00','01').strip(),e) for c,o,e in a];b=[(c,see.canon(o,'01','02').strip(),e) for c,o,e in b]
    D[f]=(a,b); print(f,a[0],b[0],a==b)
json.dump(D,open('ptr.json','w'))
