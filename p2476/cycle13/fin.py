"""Native runs of the seven, rewritten with an ordinary struct, against the C of the old route."""
from conv import *
src=open('/tmp/m13/tests/p2507/trace.c').read();open('t.c','w').write(src);subprocess.run(['gcc-14','-c','-fno-builtin','t.c','-o','t.o'],check=True)
def run(b,t,n):
    open('n.nl','w').write(t);p=subprocess.run([b,'n.nl'],capture_output=True,text=True)
    if p.returncode:return 'refused'
    open('n.c','w').write(p.stdout)
    subprocess.run(['gcc-14','-std=c17','-w','-O2','-fsanitize=address,undefined','-fno-sanitize-recover=all','-fno-builtin','n.c','t.o','-Wl,--wrap=malloc,--wrap=calloc,--wrap=free','-o',n],check=True)
    o=[]
    for f in range(4):
        q=subprocess.run(['./'+n],capture_output=True,text=True,env=dict(os.environ,P2507_FAIL=str(f)));o.append((q.returncode,q.stdout,bool(q.stderr)))
    return o
for x in R:
    if x[5].startswith('X:V1'):
        t=open('/tmp/m13/'+x[0]).read();a=run('./nl',t,'na');b=run('./nlo',conv(t)+ADD,'nb');print(x[0],'same' if a==b else (a,b),a[0],a[2])
t=open('/tmp/m13/tests/p1312/positive.nl').read();print('p1312',ch(conv(t).replace('Packet','Zpack'),'./nl'))
