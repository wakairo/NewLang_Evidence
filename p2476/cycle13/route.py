import subprocess,os,re,tempfile,collections
from concurrent.futures import ThreadPoolExecutor as E
T='/tmp/m13/';ADD='\nfn zz_added(a: usize) -> usize { a }\n'
F=[l.split()[0] for l in open('split.out') if l.count(' ')>5]
F=subprocess.run(['git','-C',T,'ls-files','*.nl'],capture_output=True,text=True).stdout.split()
def run(t,sup=0):
    with tempfile.TemporaryDirectory() as d:
        open(d+'/p.nl','w').write(t);q=subprocess.run(['./nls',d+'/p.nl'],capture_output=True,text=True,env=dict(os.environ,NLROUTE='1',NLSUP=str(sup)))
        r=re.findall(r'ROUTE (site\d) (\w+)',q.stderr);c=re.findall(r'\w+\)\[([^]]+)\]',q.stderr)
        return ('+'.join(a for a,b in r if b=='ok') or 'ordinary') if q.returncode==0 else 'X:'+(c[0] if c else '?')+str(q.returncode)
def one(f):
    t=open(T+f).read();a=run(t)
    if a[0]=='X':return
    return f,('LiveTail' in t),('OneBacking' in t),a,run(t,30),run(t+ADD),run(t+ADD,30)
with E(4) as e:R=[x for x in e.map(one,F) if x]
C=collections.Counter(x[1:2]+x[3:] for x in R)
print(len(R));print('LiveTail | route | route all old off | with fn | with fn, old off')
for k,n in C.most_common():print(n,*k)
open('route.tsv','w').write('\n'.join('\t'.join(map(str,x)) for x in R))
