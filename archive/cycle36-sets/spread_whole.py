#!/usr/bin/env python3
"""spread_whole.py NEWLANGC DIR [split|whole] [--blind] -- check, emit C, run under ASan and UBSan, and compare with the model.
--blind (split form, before the set is fixed): says only which programs are not well-formed text or types, nothing of the other answers."""
import sys,subprocess,re,pathlib,collections,tempfile
from concurrent.futures import ThreadPoolExecutor
c=sys.argv[1]; D=pathlib.Path(sys.argv[2]); form=sys.argv[3] if len(sys.argv)>3 else 'whole'; blind='--blind' in sys.argv
CASES=[(a,n) for a in(0,1) for n in(0,1,3)]
MAIN='#include "lib.h"\n#include <stdio.h>\nint main(void){for(int c=0;c<2;c++){int N[]={0,1,3};for(int i=0;i<3;i++)printf("%u ",(unsigned)r_go(c,N[i]));}return 0;}\n'
def one(l):
    k,pl,way,sh,row,m=l.split('\t'); f=D/f'{k}.{form}.nl'; p=subprocess.run([c,'--check',f],capture_output=True,text=True)
    e=re.search(r'(\d+:\d+)-\S+ error(?:\((\w+)\))?\[([A-Z0-9-]+)\]: ?(.*)',p.stderr); d=(e[2],e[3],e[4][:80],e[1]) if e else ('','',p.stderr[:200],'')
    if blind: return k,'text' if p.returncode and not re.search(r'precision|unsupported',p.stderr) else '-',d
    if p.returncode: return k,f'refused {p.returncode}',d
    with tempfile.TemporaryDirectory() as t:
        p=subprocess.run([c,'--emit-c-library',t+'/lib',f],capture_output=True,text=True)
        if p.returncode: return k,f'NO C {p.returncode}',(p.stderr[:200],)
        open(t+'/m.c','w').write(MAIN); p=subprocess.run(['gcc','-std=c17','-g','-fsanitize=address,undefined','-fno-sanitize-recover=all',t+'/m.c',t+'/lib.c','-I',t,'-o',t+'/x'],capture_output=True,text=True)
        if p.returncode: return k,'GCC',(p.stderr[:300],)
        p=subprocess.run([t+'/x'],capture_output=True,text=True); return (k,'right','') if p.returncode==0 and p.stdout.split()==m.split() else (k,'WRONG ANSWER',(p.stdout,m,p.stderr[:200]))
if not blind and int(subprocess.run(['gcc','-dumpversion'],capture_output=True,text=True).stdout.split('.')[0])<14: sys.exit('put gcc 14 first in PATH')
R=[*ThreadPoolExecutor(4).map(one,(D/'LIST.tsv').read_text().splitlines())]
print(form,collections.Counter(r[1] for r in R))
for k,v,d in R:
    if v not in('right','-'): print(v,k,*d)
