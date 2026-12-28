# gen.py N FIX [NAME]: the program of #2613 with N words; FIX bounds the depth
import sys
W=['red','blue','green','black','orange','cyan','magenta','white']
def make(n,fix):
    o=['struct Row { ok: bool, kind: u8, from: usize, line: usize }','fn word(in: span<read,u8>, s: usize, n: usize, k: u8) -> bool {','    if (s > len(in) || n > len(in) - s) { return false; } else { unit };']
    for i,w in enumerate(W[:n],1):
        o.append(f'    if (k == u8({i})) {{ return n == usize({len(w)}) && '+' && '.join(f'read(element(in, s + usize({j}))) == u8({ord(c)})' for j,c in enumerate(w))+'; } else { unit };')
    o+=['    false','}','fn color(in: span<read,u8>, s: usize, n: usize) -> u8 {']
    o+=[f'    if (word(in, s, n, u8({i}))) {{ return u8({i}); }} else {{ unit }};' for i in range(1,n+1)]
    o+=['    u8(0)','}']
    s=open('/tmp/m/i/mem35.nl').read(); s=s[s.index('fn row('):]
    if fix==1: s=s.replace('        if (k == u8(1)) {','        if (depth >= usize(64)) { return usize(0); } else { unit };\n        if (k == u8(1)) {')
    if fix==2: s=s.replace('if (at >= len(in)) {','if (at >= len(in) || depth > at || line > at + usize(1)) {')
    s=s.replace('k == u8(2) || k == u8(3)',' || '.join(f'k == u8({i})' for i in range(2,n+1)))
    return '\n'.join(o)+'\n'+s
if __name__=='__main__':
    for n in range(1,8):
        for f in range(3): open(f'/tmp/m/w35/w{n}{"abc"[f]}.nl','w').write(make(n,f))
