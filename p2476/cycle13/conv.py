"""Declare the packet as an ordinary struct of the program. Do the programs pass, and with an unrelated function too?"""
import re,subprocess,os,tempfile,collections
from concurrent.futures import ThreadPoolExecutor as E
R=[l.rstrip('\n').split('\t') for l in open('route.tsv')]
ADD='\nfn zz_added(a: usize) -> usize { a }\n'
def ch(t,b='./nls',**e):
    with tempfile.TemporaryDirectory() as d:
        open(d+'/p.nl','w').write(t);o=[]
        for m in(['--check'],[]):
            q=subprocess.run([b,*m,d+'/p.nl'],capture_output=True,text=True,env=dict(os.environ,**e))
            c=re.search(r'\w+\)\[([^]]+)\]: (.*)',q.stderr);o.append('ok' if not q.returncode else c[1]+': '+c[2][:70])
        return o
def conv(t):
    n=re.search(r'struct (\w+) \{[^}]*Option<ptr<\1>>',t)
    if not n:return None
    n=n[1]
    return f'struct Packet {{ owned_ptr: ptr<{n}>, owned_allocation: Allocation, owned_domain: LifetimeDomain }}\n'+t.replace('LiveTail','Packet')
def one(x):
    f=x[0];t=conv(open('/tmp/m13/'+f).read())
    return x,(ch(t,NLSUP='30'),ch(t+ADD,NLSUP='30')) if t else None
if __name__=='__main__':
    L=[x for x in R if x[1]=='True']
    with E(4) as e:Z=list(e.map(one,L))
    C=collections.defaultdict(list)
    for x,r in Z:C[x[3],x[5],str(r)].append(x[0])
    for k,v in sorted(C.items(),key=lambda a:-len(a[1])):print(len(v),*k,v[:7])
