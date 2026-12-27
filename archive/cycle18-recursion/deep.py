"""largest inputs that end within the default stack limit; run in a folder with deep.c as t.c and the C of a3_glob, d3_islands and e1_sort as s_NAME.c, NAME.h (ASan: detect_leaks=0)"""
import subprocess
S='s_a3_glob.c s_d3_islands.c s_e1_sort.c'.split(); T={'gcc':'/tmp/w/bin14/cc','clang':'clang'}
I=[('board 32','0 32','1'),('board 50','0 50','1'),('board 100','0 100','1'),('equal 1100','1 1100','sorted'),('random 100000','2 100000','sorted'),('*b, 1100','3 1100','0'),('name 1100','4 1100','1')]
def run(x,a): 
    r=subprocess.run([x,*a.split()],capture_output=True,text=True); return r
for c,o in [(c,o) for c in T for o in('-O0','-O1','-O2','-O3','-O0 -fsanitize=address,undefined')]:
    x='./x'; r=subprocess.run([T[c],'-std=gnu17','-w',*o.split(),'t.c',*S,'-o',x],capture_output=True,text=True)
    if r.returncode: print(c,o,r.stderr[:300]); continue
    row=[]
    for n,a,w in I:
        r=run(x,a); row.append(n+': '+('ok' if r.returncode==0 and r.stdout.strip()==w else 'limit' if 'recursion limit' in r.stderr else f'BAD {r.returncode} {r.stdout[:20]!r} {r.stderr[:200]}'))
    m=[]
    for k,top in((0,700),(1,60000),(4,200000)):
        f=lambda v:run(x,f'{k} {v}').returncode==0
        if f(top): m.append(f'>={top}'); continue
        lo,hi=1,top
        while hi-lo>1:
            v=(lo+hi)//2
            if f(v): lo=v
            else: hi=v
        r=run(x,f'{k} {top}'); m.append(f'{lo}'+('' if 'recursion limit' in r.stderr else f' CRASH {r.returncode}'))
    print(c,o,'|',' ; '.join(row),'| largest board side, equal sort, name:',m,flush=True)
