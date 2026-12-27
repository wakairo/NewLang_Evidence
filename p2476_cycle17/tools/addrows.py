import re,subprocess,os,sys,shutil
R='/home/user/NewLang_Compiler/';C='/home/user/w/x_p17/newlangc'
src=open(R+'tests/p2476/specialized/run.py').read()
ns={'__file__':R+'tests/p2476/specialized/run.py'}
sys.argv=['run.py',C,'gcc-14','none']
exec(src[:src.index('rows = [')],ns)
from pathlib import Path
w=Path('/tmp/addrows');shutil.rmtree(w,ignore_errors=True);w.mkdir()
ns['quiet']('gcc-14','-std=c17','-fno-builtin','-c',R+'tests/p2476/specialized/watch.c','-o',w/'watch.o')
def does(path):
    t=open(path).read();s=w/'x.nl';s.write_text(ns['declared']('LiveTail',t));g=w/'x.c'
    ns['quiet'](C,'--emit-c17-to',g,s);x=w/'y.c';x.write_text(ns['watched'](g.read_text()));g.unlink()
    ns['quiet']('gcc-14','-std=c17','-O1','-fno-builtin','-fsanitize=address,undefined','-Wno-tautological-compare',x,w/'watch.o','-Wl,--wrap=malloc,--wrap=free','-o',w/'y')
    o=[]
    for k in range(9):
        r=ns['call'](w/'y',P2476_FAIL=str(k));assert r.returncode==0 and not r.stderr,r
        if k and f'N{k}:' not in r.stdout:break
        o.append(r.stdout.strip())
    return ' | '.join(o)
P=R+'tests/p2476/specialized/programs.tsv';L=open(P).read().splitlines()
new=[]
for l in L[1:]:
    f=l.split('\t')
    if f[4]=='P13-JOIN-PRECISION' and 'LT-same' in f[0]: f[4]='accepted';f[5]=does(R+f[0])
    new.append('\t'.join(f))
for d in open('/home/user/w/i16/dependents.tsv'):
    d=d.split('\t')
    if 'p2199-LT-same' not in d[1]:continue
    n,h=re.match(r'(\S+) \((\w+)\)',d[1]).groups();to='tests/p2476/specialized/made/'+n
    shutil.copy(f'/home/user/w/inl16/{h}.nl',R+to)
    new.append('\t'.join((to,'LiveTail',d[3].replace(' LT same',''),'accepted','accepted',does(R+to))))
open(P,'w').write('\n'.join([L[0]]+new)+'\n')
