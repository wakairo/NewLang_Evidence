import runpy,subprocess
m=runpy.run_path('tests/p1393/retained_live.py'); W='/home/user/w/'
s=open('tests/p1393/sources/P3-C-live-shared-tail-writer.nl').read()
import itertools
for g in [k for k in m if k.endswith('negative_sources') or k.endswith('negatives')]:
    print(g)
    try: L=list(m[g](s))
    except Exception as e: print(' err',e); continue
    for n,d,t in L:
        p=f'/tmp/v_{n}.nl'; open(p,'w').write(t); r=[]
        for b in('b0','b1'):
            x=subprocess.run([W+b+'/newlangc','--check',p],capture_output=True,text=True); r.append((x.returncode,x.stderr.split('error')[-1][:55]))
        print(' ',n,d,r)
print('--- native')
import os
for f in sorted(os.listdir('/tmp')):
    if not(f.startswith('v_') and f.endswith('.nl')): continue
    c='/tmp/'+f[:-3]+'.c'
    if subprocess.run([W+'b1/newlangc','--emit-c17-to',c,'/tmp/'+f],capture_output=True).returncode: print(f,'rejected'); continue
    e=c[:-2]; subprocess.run(['gcc-14','-O2','-fsanitize=address,undefined','-fno-sanitize-recover=all','-fno-builtin-malloc','-fno-builtin-free',c,'tests/p2429/trace.c','-Wl,--wrap=malloc,--wrap=free','-o',e],check=True)
    bad=[]
    for at in range(6):
        for later in (0,1):
            r=subprocess.run([e],env=dict(os.environ,P2429_FAIL=str(at),P2429_LATER=str(later)),capture_output=True,text=True)
            ev=r.stdout.split(); A=sorted(x[1:] for x in ev if x[0]=='A'); F=sorted(x[1:] for x in ev if x[0]=='F')
            if r.returncode or r.stderr or A!=F or (at==0 and len(A)!=5): bad.append((at,later,r.returncode,r.stdout))
    print(f,'BAD' if bad else 'ok',bad[:2])
