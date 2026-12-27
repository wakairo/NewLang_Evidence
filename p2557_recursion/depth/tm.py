import subprocess,os
from v2 import v2
for c,o in(('gcc-14','-O2'),('clang','-O2'),('gcc-14','-O3'),('gcc-14','-O0')):
    print(c,o,'none count bytes')
    for p in('fib','ack','even','tree'):
        r=[]
        s=open(f'../cost/{p}.c').read(); b=subprocess.run(['/tmp/b/r5',f'../cost/{p}.nl'],capture_output=True,text=True).stdout
        for t in(v2(s,'nopass'),s,b):
            open('q.c','w').write(t); subprocess.run([c,o,'-std=c17','-w','q.c','-o','q'],check=True); m=9
            for _ in range(7):
                a=os.times().children_user; subprocess.run(['./q'],check=True); m=min(m,os.times().children_user-a)
            r.append(f'{m:.2f}')
        print(f'{p:6}',*r,flush=True)
