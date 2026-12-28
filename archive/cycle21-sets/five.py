"""five.py: the five points of #2615 for one version, against another: wrong acceptance, lost acceptance, seconds, memory, diagnosis.
  five.py sets R18 R19 R20 OUT [DRAFTS.json]    writes OUT/editing, OUT/limits, OUT/bad (the 120 published wrong originals, with the line of the fault),
                                                OUT/good and, privately, OUT/drafts (versions that a model really wrote in test D of #2568; only counts may be published)
  five.py measure COMPILER SETS CORPUS OUT.tsv  one --check of every program; CORPUS is the folder of ../cycle20-summary/corpus.py, or - for none. About 5 minutes
  five.py compare OLD NEW OLD.tsv NEW.tsv [SETS CORPUS]  the tables. With SETS and CORPUS, what looks slower is timed again, both versions one after the other
Every check may use 4 GB of address space (a small machine) and 150 s: DEAD means that it ended there without a diagnosis that helps."""
import sys,os,re,subprocess,pathlib,collections,json,resource,signal
from concurrent.futures import ThreadPoolExecutor
H=pathlib.Path(__file__).resolve().parent; GB=1<<30
WRONG={'limits/continue','limits/writes','bad/r18','bad/r19','bad/r20'}     # here a program with a line of its fault is wrong
# limits/words without the guard was taken for wrong until PR 2619 proved it: `line` grows only with `at`, and a span is not longer than PTRDIFF_MAX, so `line + 1` cannot overflow
SMALL=re.compile('LIMIT|MEMORY|INTERNAL|CAPACITY')
def lim(): resource.setrlimit(resource.RLIMIT_AS,(4*GB,4*GB)); resource.setrlimit(resource.RLIMIT_CPU,(150,150))
def ck(c,p):
    q=subprocess.Popen([c,'--check',str(p)],stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,preexec_fn=lim); e=q.stderr.read().decode(errors='replace'); _,s,u=os.wait4(q.pid,0); q.returncode=0
    x=os.waitstatus_to_exitcode(s); D=re.findall(r':(\d+):\d+-[\d:]+: error\(\w+\)\[([A-Z0-9-]+)\]',e)
    code=D[0][1] if D else (re.search(r'error(?:\(\w+\))?\[([A-Z0-9-]+)\]',e) or [0,'-'])[1]
    return 'ok' if x==0 else 'no' if x==3 and D and not SMALL.search(code) else 'DEAD',code if x else '-',int(D[0][0]) if D else 0,u.ru_utime+u.ru_stime,u.ru_maxrss/1024
def rows(sets,corpus):
    for s in('good','bad','editing','limits','drafts'):
        f=pathlib.Path(sets)/s/'LIST.tsv'
        if f.exists():
            for l in open(f): k,n,a,b,_=l.split('\t'); yield s+'/'+k,n,int(a),int(b),f.parent/k/(n+'.nl')
    if corpus!='-':
        for l in open(pathlib.Path(corpus)/'LIST.tsv'): g,n=l.split('\t')[:2]; yield 'fixed/'+g,n,0,0,pathlib.Path(corpus)/g/(n+'.nl')
def measure(c,sets,corpus,out):
    R=list(rows(sets,corpus)); hungry=lambda r:r[0].startswith(('drafts','limits/words')); O=[]
    for jobs,part in((2,[r for r in R if hungry(r)]),(4,[r for r in R if not hungry(r)])):
        with ThreadPoolExecutor(jobs) as x: O+=[(*r[:4],*v) for r,v in zip(part,x.map(lambda r:ck(c,r[4]),part))]
    open(out,'w').write(''.join('\t'.join(f'{v:.3f}' if isinstance(v,float) else str(v) for v in r)+'\n' for r in O)); print(len(O))
def load(f):
    R=collections.OrderedDict()
    for l in open(f): g,n,a,b,v,c,at,s,m=l.rstrip('\n').split('\t'); R[g,n]=(int(a),int(b),v,c,int(at),float(s),float(m))
    return R
def compare(old,new,fo,fn,sets=None,corpus=None):
    A,B=load(fo),load(fn); K=[k for k in A if k in B]; P={(r[0],r[1]):r[4] for r in rows(sets,corpus)} if sets else {}
    slow=[k for k in K if B[k][5]>.3 and B[k][5]>1.15*A[k][5]]
    def again(k):
        t=[[ck(c,P[k])[3] for c in(old,new)] for _ in(1,2)]; return k,min(x[0] for x in t),min(x[1] for x in t)
    if P:
        with ThreadPoolExecutor(3) as x:
            for k,a,b in x.map(again,slow): A[k]=(*A[k][:5],a,A[k][6]); B[k]=(*B[k][:5],b,B[k][6])
    wrong=lambda k:k[0] in WRONG and A[k][0]>0; at=lambda R,k:R[k][2]=='no' and R[k][0]<=R[k][4]<=R[k][1]
    fam=lambda k:k[0].split('/')[0] if k[0][:5] in('fixed',) and k[0] not in('fixed/mix','fixed/refs') else k[0]
    G=collections.OrderedDict()
    for k in K: G.setdefault(fam(k),[]).append(k)
    print('| set | programs | accepted | wrong accepted | lost, new | seconds, taken | x | seconds, refused | x | largest MB, taken | largest MB, refused | DEAD | first diagnosis at the place |\n|'+' --- |'*13)
    for g,I in [*G.items(),('all',K)]:
        ok=[k for k in I if A[k][2]==B[k][2]=='ok']; no=[k for k in I if A[k][2]!='ok' and B[k][2]!='ok']; s=lambda R,J:sum(R[k][5] for k in J); m=lambda R,J:max([R[k][6] for k in J] or [0]); W=[k for k in I if A[k][0]>0 and (wrong(k) or k[0].startswith('editing'))]
        x=lambda J:f'{s(B,J)/s(A,J):.2f}' if s(A,J)>.5 else '-'
        print(f'| {g} | {len(I)} | {sum(A[k][2]=="ok" for k in I)}, {sum(B[k][2]=="ok" for k in I)} | {sum(wrong(k) and A[k][2]=="ok" for k in I)}, {sum(wrong(k) and B[k][2]=="ok" for k in I)} | {sum(A[k][2]=="ok"!=B[k][2] for k in I)}, {sum(B[k][2]=="ok"!=A[k][2] for k in I)} | {s(A,ok):.1f}, {s(B,ok):.1f} | {x(ok)} | {s(A,no):.1f}, {s(B,no):.1f} | {x(no)} | {m(A,ok):.0f}, {m(B,ok):.0f} | {m(A,no):.0f}, {m(B,no):.0f} | {sum(A[k][2]=="DEAD" for k in I)}, {sum(B[k][2]=="DEAD" for k in I)} | {f"{sum(at(A,k) for k in W)}, {sum(at(B,k) for k in W)} of {len(W)}" if W else "-"} |')
    show=lambda t,L,f:print(f'\n{t}: {len(L)}',*[f(k) for k in L[:25]],sep='\n  ')
    n=lambda k:f'{k[0]} {k[1] if not k[0].startswith("drafts") else "(private)"}'
    show('LOST',[k for k in K if A[k][2]=='ok'!=B[k][2]],lambda k:f'{n(k)} {B[k][2:5]} {A[k][5]:.2f}')
    show('NEWLY TAKEN',[k for k in K if B[k][2]=='ok'!=A[k][2]],lambda k:f'{n(k)} was {A[k][3:5]}')
    show('WRONG BUT ACCEPTED by NEW',[k for k in K if wrong(k) and B[k][2]=='ok'],n)
    show('over 1.2 times, 0.5 s or more',sorted([k for k in K if B[k][5]>=.5 and B[k][5]>1.2*A[k][5]],key=lambda k:A[k][5]-B[k][5]),lambda k:f'{n(k)} {B[k][2]} {A[k][5]:.2f} -> {B[k][5]:.2f}')
    show('memory over 1.2 times and 256 MB',sorted([k for k in K if B[k][6]>max(256,1.2*A[k][6])],key=lambda k:-B[k][6]),lambda k:f'{n(k)} {B[k][2]} {A[k][6]:.0f} -> {B[k][6]:.0f}')
    show('DEAD with NEW',[k for k in K if B[k][2]=='DEAD'],lambda k:f'{n(k)} {B[k][3]} {B[k][5]:.1f} s {B[k][6]:.0f} MB; was {A[k][2]}')
    show('first diagnosis differs',[k for k in K if A[k][2]!='ok'!=B[k][2] and A[k][3:5]!=B[k][3:5]],lambda k:f'{n(k)} {A[k][3:5]} -> {B[k][3:5]}')
    J=[k for k in K if A[k][2]!='ok' and k[0].startswith('editing')]; print('\nediting, refused, first codes of NEW:',dict(collections.Counter(B[k][3] for k in J).most_common(12)))
def sets(r18,r19,r20,out,drafts=None):
    import editing,hashlib; O=pathlib.Path(out); O.mkdir(parents=True,exist_ok=True); r18,r19,r20=map(pathlib.Path,(r18,r19,r20))
    for a in([H/'editing.py',r18,r19,r20,O/'editing'],[H/'limits.py',O/'limits']): subprocess.run([sys.executable,*map(str,a)],check=True)
    def put(s,L):
        R=[]
        for k,n,a,b,t in L: (O/s/k).mkdir(parents=True,exist_ok=True); (O/s/k/(n+'.nl')).write_text(t); R.append((k,n,a,b,hashlib.sha256(t.encode()).hexdigest()))
        (O/s/'LIST.tsv').write_text(''.join('\t'.join(map(str,r))+'\n' for r in R)); print(s,len(R))
    put('good',[(n[:3],n[4:],0,0,t) for n,t in editing.originals(r18,r19,r20)])
    tab=lambda f,c:{(x:=l.split('\t'))[0]:int(x[c]) for l in f.read_text().splitlines()[1:]}
    line={'r18':{m[1]:int(m[2]) for l in open(r18/'BAD.md') if (m:=re.match(r'\| (B\d+) \|.*?\| (\d+) \| [^|]*\|\s*$',l))},'r19':tab(r19/'expected_negative.tsv',3),'r20':tab(r20/'expected/bad.tsv',2)}
    put('bad',[(g,p.stem.split('_')[0],line[g][p.stem.split('_')[0]],line[g][p.stem.split('_')[0]],p.read_text()) for g,d in(('r18',r18/'bad'),('r19',r19/'neg'),('r20',r20/'bad')) for p in sorted(d.iterdir()) if p.suffix in('.nl','.pank')])
    if drafts: put('drafts',[('refused' if d['refused'] else 'taken',str(i),0,0,d['code']) for i,d in enumerate(json.load(open(drafts)))])
if __name__=='__main__':
    sys.path.insert(0,str(H)); {'sets':sets,'measure':measure,'compare':compare}[sys.argv[1]](*sys.argv[2:])
