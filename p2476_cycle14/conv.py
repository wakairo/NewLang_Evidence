"""Replace the built-in LiveTail with a struct declared in the program; which of them write C with every old entry stopped?  usage: conv.py TREE COMPILER OUTDIR"""
import re,subprocess,os,sys,collections
T,B,O=sys.argv[1]+'/',sys.argv[2],sys.argv[3];os.makedirs(O,exist_ok=True)
def conv(t,name='Packet'):
    n=re.search(r'struct (\w+) \{[^}]*Option<ptr<\1>>',t)
    return n and f'struct {name} {{ owned_ptr: ptr<{n[1]}>, owned_allocation: Allocation, owned_domain: LifetimeDomain }}\n'+re.sub(r'\bLiveTail\b',name,t)
C=collections.defaultdict(list)
for l in open('route.tsv'):
    x=l.rstrip('\n').split('\t')
    if x[9][0]!='X' or x[2]!='LiveTail':continue
    t=open(T+x[0]).read();c=conv(t,'Packet' if not re.search(r'\bPacket\b',t) else 'LivePacket');r=[]
    p=O+'/'+x[0].replace('/','__');open(p,'w').write(c or '')
    for m in('--check',''):
        q=subprocess.run([B,*filter(None,[m]),p],capture_output=True,text=True,env=dict(os.environ,NLSUP='30'))
        e=re.search(r'\w+\)\[([^]]+)\]: (.*)',q.stderr);r.append('ok' if not q.returncode else e[1]+': '+e[2][:70])
    C[x[1],*r].append(x[0])
for k,v in sorted(C.items(),key=lambda a:-len(a[1])):print(len(v),*k,v if len(v)<9 else v[:2])
open('conv.tsv','w').write(''.join('\t'.join((f,*k))+'\n' for k,v in C.items() for f in v))
