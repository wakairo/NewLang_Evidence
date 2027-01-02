"""chain.py NEWLANGC DIR|LIST... [--every K]: stage 2 of #2596, an audit that carries what a callee takes for granted to its caller.
  asked    every call that the source writes inside a definition that the audit took has an `inside` line (counted by function, callee and node; where a function further down calls the same callee the count cannot tell, and that is said)
  lacks    `carried_lacks` or `carried_changed`: walking the body needed more than what was carried, or changed what the summary does not say. Must never stand
  unreached what only an arm that never runs needs (told apart since 68b665b0d); every one is listed, so that it can be looked at
  rests    `rests_on` of a call is empty exactly when following `relies_on` and `assumed` to the end (premises.py, stage 1) finds no promise of a person and no cycle; a difference is listed
and breach.py's functions: a function that only hands its parameters on must take for granted exactly what the last one does (chain.py NEWLANGC --hand)."""
import sys,os,re,json,pathlib,subprocess,collections
from concurrent.futures import ThreadPoolExecutor
import calls as K
def audit(f): r=subprocess.run([NEW,'--audit-summaries',f],capture_output=True,text=True,timeout=300); return r.returncode,[json.loads(x) for x in r.stdout.split('\n') if x[:1]=='{']
def vows(fn,x,seen):
    if x in seen: return set()
    seen.add(x); l=fn.get(x); v=set()
    if l is None: return {'?'}
    for a in l.get('assumed') or []:
        for k,n in(('asserted:','assert'),('promised: an unchecked','unchecked'),('promised: what a function of C','C'),('no name:','no name')):
            if a.startswith(k): v.add(n)
    for y in l.get('relies_on') or []: v|=vows(fn,y,seen)
    return v
def one(f):
    N=collections.Counter(); ex=[]; S=K.sites(pathlib.Path(f).read_text(errors='replace'))
    if not S: return N,ex
    k=subprocess.run([NEW,'--check',f],capture_output=True).returncode; r,J=audit(f); N[f'audit and --check agree: {k==r}']+=1
    if k!=r: ex.append(('exit',f,k,r))
    fn={l['function']:l for l in J if 'function' in l and 'SUMMARY-WRONG' not in l}; I=collections.defaultdict(set); below=collections.defaultdict(set)
    for l in J:
        if 'inside' in l: I[l['inside'],l['callee']].add(l['at'])
        for b in('carried_lacks','carried_changed'):
            if l.get(b): N[b.upper()]+=1; ex.append((b,f,str(l)[:200]))
        if l.get('carried_unreached'): N['carried_unreached']+=1; ex.append(('unreached',f,l.get('inside'),l.get('callee'),l['carried_unreached'][:2]))
    P=collections.Counter(S.values()); D=collections.defaultdict(set)
    for a,b in P: D[a].add(b)
    def deep(x,seen):
        for y in D[x]:
            if y not in seen: seen.add(y); deep(y,seen)
        return seen
    for (a,b),n in P.items():
        if k!=0 or not fn.get(a,{}).get('collected'): N['call in a definition that was not taken, or a refused program']+=n; continue
        if len(I[a,b])<n: N['NOT ASKED inside']+=n-len(I[a,b]); ex.append(('inside',f,a,b,n,len(I[a,b])))
        elif any(b in D[y] for x in D[a] for y in deep(x,{x})): N['asked inside, as far as the count can tell']+=n
        else: N['asked inside']+=n
    if k==0:
        for l in J:
            if 'call' in l and l['from'] and 'rests_on' in l:
                v=vows(fn,l['call'],set()); q=bool(l['rests_on'])
                if '?' in v: N['rests_on: the end cannot be followed']+=1; continue
                N[f'rests_on told {q}, followed {bool(v)}']+=1
                if q!=bool(v): ex.append(('rests '+str(q),f,l['call'],l['rests_on'][:2],sorted(v)))
    return N,ex
if __name__=='__main__':
    A=sys.argv[1:]; every=1; NEW=os.path.abspath(A[0]); K.NEW=NEW
    if '--hand' in A:
        import breach as B,tempfile; bad=[]; n=0
        for x in B.every():
            if x[2]==0 or not B.good(x): continue
            with tempfile.TemporaryDirectory() as d:
                f=d+'/a.nl'; open(f,'w').write(B.make(x)); fn={l['function']:l for l in audit(f)[1] if 'function' in l}; n+=1; a,b=(set(fn.get(g,{}).get('assumed') or ['none told']) for g in('f0',f'f{x[2]}'))
                if a!=b: bad.append((x,sorted(a),sorted(b)))
        print('handed on',n,'another list',len(bad)); [print('  ',b) for b in bad[:6]]; sys.exit()
    if '--every' in A: i=A.index('--every'); every=int(A[i+1]); del A[i:i+2]
    for d in A[1:]:
        F=([x for x in open(d).read().split('\n') if x] if os.path.isfile(d) else sorted(map(str,pathlib.Path(d).rglob('*.nl'))))[::every]; R=[*ThreadPoolExecutor(4).map(one,F)]; T=sum((n for n,_ in R),collections.Counter()); print(f'\n{d}: programs {len(F)}'); [print(f'  {n:6} {k}') for k,n in sorted(T.items())]; c=collections.Counter()
        for _,e in R:
            for x in e:
                c[x[0]]+=1
                if c[x[0]]<4: print('   ',*x)
