#!/usr/bin/env python3
"""wide69 の乱数で、基準が受理し候補が断る物だけを数える（動かさないので速い）。usage: lostonly34.py 種 本数 基準 候補"""
import sys,subprocess,tempfile,collections; sys.path.insert(0,__file__.rsplit('/',1)[0]); s0,N,B,C=int(sys.argv[1]),int(sys.argv[2]),*sys.argv[3:5]; sys.argv=['x']; import wide69 as w
from concurrent.futures import ThreadPoolExecutor
def one(s):
    o=[]
    for cut in(False,True):
        p=w.prog(s,cut)
        if not p: continue
        with tempfile.NamedTemporaryFile('w',suffix='.nl') as f:
            f.write(p[0]); f.flush(); q=[subprocess.run([k,'--check',f.name],capture_output=True,text=True) for k in(B,C)]
            g=q[1].stderr; o.append((q[0].returncode==0,q[1].returncode==0,g[g.find('[')+1:g.find(']')] if q[1].returncode else '',p[1],s,cut))
    return o
c=collections.Counter(); L=collections.defaultdict(list)
with ThreadPoolExecutor(4) as p:
    for r in p.map(one,range(s0*10**7+1,s0*10**7+1+N)):
        for b,a,g,bad,s,cut in r:
            c['本']+=1; c['基準']+=b; c['候補']+=a
            if b and not a: L[g,'印 '+('悪' if bad else '良')].append((s,cut))
print(dict(c)); [print('  失う',k,len(v),v[:6]) for k,v in L.items()]
