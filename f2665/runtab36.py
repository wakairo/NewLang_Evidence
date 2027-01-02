"""正解が「良」の表の本を、作ったCまで動かす（ASan・UBSan、2つの条件の4通り）。usage: runtab36.py N（N本に1本） chase|alias newlangc…"""
import sys,subprocess,collections,tempfile,os
from concurrent.futures import ThreadPoolExecutor
sys.argv=['x']+sys.argv[1:]; KS=sys.argv[3:]; W=sys.argv[2]; n=int(sys.argv[1]); sys.argv=['x','-n1']; sys.path.insert(0,'.'); import re; sys.argv=['x',KS[0],KS[-1]]; import line35; sys.argv=['x','-n1']
D='#include "l.h"\nint main(void){ for(int i=0;i<4;++i) go(i&1,i>>1); return 0; }\n'
if W=='alias':
    import aliastab36 as M; S=[z[3] for z in M.X if not z[2]][::n]
else:
    import chasetab36 as T; S=[x[5] for x in T.L if not x[4]][::n]
def go(s):
    o=[]
    for K in KS:
        with tempfile.TemporaryDirectory() as d:
            open(d+'/a.nl','w').write(s); p=subprocess.run([K,'--check',d+'/a.nl'],capture_output=True)
            if p.returncode: o.append('断る'); continue
            p=subprocess.run([K,'--emit-c-library',d+'/l',d+'/a.nl'],capture_output=True,text=True)
            if p.returncode: o.append('Cにならない '+p.stderr[:120].replace(d,'')); continue
            C=re.sub(r'(\*const nl_span_\d+ = )(\w+)\.data \+ (\w+);',r'\1\2.data + nl_ck(\3, \2.length);',open(d+'/l.c').read())
            open(d+'/l.c','w').write(line35.CK+C); open(d+'/m.c','w').write(D)
            g=subprocess.run(['gcc-14','-w','-O0','-fsanitize=address,undefined','-fno-sanitize-recover','l.c','m.c','-o','x'],cwd=d,capture_output=True,text=True)
            if g.returncode: o.append('C組めない'); continue
            r=subprocess.run(['./x'],cwd=d,capture_output=True,env={**os.environ,'LEFT':'-1'}).returncode; o.append('動く' if r==0 else f'止まる {r}')
    return tuple(o)
with ThreadPoolExecutor(4) as e: print(len(S),collections.Counter(e.map(go,S)))
