# usage: run.py NEWLANGC OUTDIR  : raw measurement, one pass; no judgement here
import json,os,subprocess,sys,time
from concurrent.futures import ThreadPoolExecutor
H=os.path.dirname(os.path.abspath(__file__)); O=f'{H}/orig'
nl,out=os.path.abspath(sys.argv[1]),os.path.abspath(sys.argv[2]); os.makedirs(out)
W='-std=c17 -Wall -Wextra -Wpedantic -Werror'.split()
MODES={'O0':['-O0'],'O2':['-O2'],'O3':['-O3'],'SAN':['-O1','-g','-fsanitize=address,undefined','-fno-sanitize-recover=all']}
def sh(c,t=60):
    try: p=subprocess.run(c,capture_output=True,text=True,errors='replace',timeout=t); return dict(rc=p.returncode,out=p.stdout[-3000:],err=p.stderr[-3000:])
    except subprocess.TimeoutExpired: return dict(rc='timeout',out='',err='')
def one(e):
    s=f"{O}/{e['file']}"; w=f"{out}/{e['id']}"; os.makedirs(w); r={'id':e['id'],'check':sh([nl,'--check',s])}
    if r['check']['rc']!=0 or e['run']=='check': return r
    if e['run']=='lib':
        r['emit']=sh([nl,'--emit-c-library',f'{w}/unit',s])
        srcs=[f'{w}/unit.c',f'{w}/driver.c']
        open(f'{w}/driver.c','w').write('#include "unit.h"\n#include <stdbool.h>\n#include <stddef.h>\n#include <stdint.h>\n#define CK(x) do { if (!(x)) return __LINE__; } while (0)\nint main(void) {\n'+e['driver'].replace('; ',';\n')+'\nreturn 0;\n}\n')
    else:
        r['emit']=sh([nl,'--emit-c17-to',f'{w}/unit.c',s]); srcs=[f'{w}/unit.c']
    if r['emit']['rc']!=0: return r
    for m,f in MODES.items():
        c=sh(['gcc-14',*W,*f,*srcs,'-o',f'{w}/{m}'],180); r['cc_'+m]=c
        if c['rc']==0: r['run_'+m]=sh([f'{w}/{m}'],10)
    return r
M=json.load(open(f'{O}/manifest.json')); t=time.time()
with ThreadPoolExecutor(4) as x: R=list(x.map(one,M))
json.dump(R,open(f'{out}/raw.json','w'),ensure_ascii=False,indent=1); print(len(R),'items',round(time.time()-t),'s')
