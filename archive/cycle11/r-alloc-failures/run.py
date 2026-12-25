"""usage: run.py NEWLANGC ORIGINALS_DIR WORK_DIR  (WORK_DIR must exist; needs gcc-14)

Runs every accepted Track R original at O0, O2 and ASan/UBSan, then once more per
allocation call with that call failing.  Leaks, double frees and foreign frees are errors.
"""
import subprocess as S,os,sys
NEWLANGC,ORIG,WORK=map(os.path.abspath,sys.argv[1:4]); HERE=os.path.dirname(os.path.abspath(__file__)); os.chdir(ORIG)
W=['-Wl,'+','.join('--wrap='+x for x in('calloc','malloc','realloc','aligned_alloc','free'))]
tot=0;acc=0;rows=[]
ids=[f'{g}{i:02}' for g,n in(('A',10),('B',12),('C',14),('D',6)) for i in range(1,n+1)]
srcs=[(i,f'orig/{i}.nl') for i in ids]+[(i+'r2',f'rev2/{i}.nl') for i in('B05','C06','D02')]
for i,s in srcs:
    c=f'{WORK}/{i}.c'
    p=S.run([NEWLANGC,'--emit-c17-to',c,s],capture_output=True,text=True)
    if p.returncode: rows.append((i,'reject',(p.stderr+p.stdout).split('\n')[0][-110:]));continue
    acc+=1;res=[];pts=0
    for t,fl in(('O0',['-O0']),('O2',['-O2']),('san',['-O1','-fsanitize=address,undefined','-fno-sanitize-recover'])):
        e=f'{WORK}/{i}.{t}'
        S.run(['gcc-14','-std=c17','-Wall','-Wextra','-Werror',*fl,c,HERE+'/wrap.c','-o',e,*W],check=True)
        def go(k):
            r=S.run([e],env={**os.environ,'FAILAT':str(k),'REP':WORK+'/rep'},capture_output=True); n,l,b=map(int,open(WORK+'/rep').read().split()); return r.returncode,n,l,b
        z=go(-1); res.append(z)
        for k in range(1,z[1]+1): res.append(go(k)); pts+=(t=='O0')
    ok=all(r[0]==0 and r[2]==0 and r[3]==0 for r in res); tot+=pts
    rows.append((i,'run','ok' if ok else res,pts))
for r in rows: print(*r)
print('accepted',acc,'failure points',tot)
