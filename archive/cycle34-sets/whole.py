"""whole.py run NEWLANGC SETS CORPUS OUT.tsv   every program of ../cycle21-sets/five.py once: --check, and for what passes (and every 10th refused one) the C. Seconds are those of the processor, so several jobs beside it do little harm.
whole.py diff OLD.tsv NEW.tsv [--names]      what differs in verdict, in the words of the diagnosis, in the C; check and C apart. OUT.tsv begins with the nine columns of five.py, so `five.py compare` reads it after `cut -f1-9`.
DRAFTS=1 takes the programs that want much memory as well (4 minutes more); the old one is measured only once. Names of private sets are never printed."""
import sys,os,re,resource,subprocess,pathlib,collections,tempfile,hashlib,zlib
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'cycle21-sets')); import five as F
h=lambda b:hashlib.sha256(b).hexdigest()[:16]
def one(j):
    c,r=j; g,n,a,b,p=r
    with tempfile.TemporaryDirectory(dir='/dev/shm') as d:
        with open(d+'/.e','wb+') as e:
            q=subprocess.Popen([c,'--check',str(p)],stdout=subprocess.DEVNULL,stderr=e,cwd=d); _,s,u=os.wait4(q.pid,0); q.returncode=0; e.seek(0); t=e.read()
        x=os.waitstatus_to_exitcode(s); D=re.findall(r':(\d+):\d+-[\d:]+: error\(\w+\)\[([A-Z0-9-]+)\]',t.decode(errors='replace')); code=D[0][1] if D else (re.search(r'error(?:\(\w+\))?\[([A-Z0-9-]+)\]',t.decode(errors='replace')) or [0,'-'])[1]
        v='ok' if x==0 else 'no' if x==3 and D and not F.SMALL.search(code) else 'DEAD'; C='-'; cs=0
        if (x==0 or zlib.crc32(n.encode())%10==0) and not g.startswith(('drafts','limits','editing')):
            src=open(p,'rb').read(); lib=b'export(c)' in src; ext=b'extern(c)' in src; open(d+'/e.h','w').close()
            q=subprocess.Popen([c,'--emit-c-library','lib',*(['--c-header','e.h'] if ext else []),str(p)] if lib or ext else [c,'--emit-c17-to','out.c',str(p)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,cwd=d); _,s,w=os.wait4(q.pid,0); q.returncode=0; y=os.waitstatus_to_exitcode(s); cs=w.ru_utime+w.ru_stime
            C=f'{y}:'+h(b''.join(f.name.encode()+re.sub(rb'sources sha256:\w+',b'',f.read_bytes()) for f in sorted(pathlib.Path(d).glob('*')) if f.name[0]!='.')) if y==0 else str(y)
    return '\t'.join(map(str,(g,n,a,b,v,code if x else '-',int(D[0][0]) if D else 0,f'{u.ru_utime+u.ru_stime:.3f}',f'{u.ru_maxrss/1024:.3f}',h(t.replace(str(p).encode(),b'F')),x,C,f'{cs:.3f}')))+'\n'
if sys.argv[1]=='run':
    c,S,K,out=sys.argv[2:6]; c=os.path.abspath(c); R=list(F.rows(S,K)); hungry=lambda r:r[0].startswith(('drafts','limits/words')); O=[]; resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30)); P=[(4,[r for r in R if not hungry(r)]),(2,[r for r in R if hungry(r)])]
    for jobs,part in P if os.environ.get('DRAFTS') else P[:1]:
        with ProcessPoolExecutor(jobs) as x: O+=x.map(one,[(c,r) for r in part],chunksize=16)
    open(out,'w').write(''.join(O)); print(len(O))
else:
    A,B=({tuple((t:=l.rstrip('\n').split('\t'))[:2]):t for l in open(f)} for f in sys.argv[2:4]); K=[k for k in A if k in B]; d=collections.defaultdict(list)
    for k in K:
        a,b=A[k],B[k]
        if a[10]!=b[10]: d['accepted before, not now' if a[10]=='0' else 'newly accepted' if b[10]=='0' else 'other exit'].append(k)
        elif a[9]!=b[9]: d['words of the diagnosis'].append(k)
        if a[11]!=b[11] and a[10]==b[10]: d['C'].append(k)
        for w,t in(('old',a),('new',b)):
            if t[11]!='-' and (t[10]=='0')!=(t[11][0]=='0') and t[10] in '03': d['check and C apart, '+w].append(k)
        if int(b[10])<0 or int(b[10]) not in(0,3): d['neither taken nor refused (exit not 0 or 3)'].append(k)
    for w in(0,1): T=(A,B)[w]; print(('old','new')[w],'programs',len(K),'accepted',sum(T[k][10]=='0' for k in K),'C written',sum(T[k][11][:2]=='0:' for k in K),f'seconds check {sum(float(T[k][7]) for k in K):.0f}, C {sum(float(T[k][12]) for k in K):.0f}, largest MB {max(float(T[k][8]) for k in K):.0f}')
    for n,l in sorted(d.items()): print(n,len(l),dict(collections.Counter(k[0] if not k[0].startswith('drafts') else 'drafts' for k in l).most_common(8)),[k for k in l if not k[0].startswith('drafts')][:6])
