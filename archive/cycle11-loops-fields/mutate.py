"""mut.py NEWLANGC SEED N: change one or two places in accepted programs at random; report what is accepted and goes wrong by the judge."""
import sys,json,re,random,subprocess,collections,glob
from multiprocessing import Pool
sys.path.insert(0,'HIDDEN/generator'); import judge4
NL,SEED,N=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
def load():
    L=[]
    for x in('loops','fields'):
        for h,s in(('pub',f'{x}-public.jsonl'),('hid',f'HIDDEN/{x}-hidden.jsonl')):
            ok={l.split('\t')[0] for l in open(f'RESULTS/{x}-{h}.tsv') if '\tNATIVE\t' in l}
            L+=[re.sub(r' assert\(v\d.*\n','',z['source']) for z in map(json.loads,open(s)) if z['id'] in ok and z['expected']=='safe']
    return sorted(set(L))
def mutate(s,r):
    i=s.index('fn main'); f,m=s[:i],s[i:]
    b=f.index('usize {')+7 if 'usize {' in f else 0
    names=sorted(set(re.findall(r'\blet (\w+) =|\((\w+) = |, (\w+) = ',f[b:]) and [y for x in re.findall(r'\blet (\w+) =|\((\w+) = |, (\w+) = |(\w+): usize',f) for y in x if y and y not in('s','t','u')]))
    for _ in range(r.choice((1,1,2))):
        T=[(k.start(),k.end(),'v') for k in re.finditer(r'\b(%s)\b(?! [=:]|\()'%'|'.join(names),f) if k.start()>b and f[k.start()-4:k.start()]!='let '] if names else []
        T+=[(k.start(),k.end(),'c') for k in re.finditer(r'usize\((\d+)\)',f) if k.start()>b]+[(k.start(1),k.end(1),'o') for k in re.finditer(r' (<|<=|>|>=|==) ',f) if k.start()>b]
        T+=[(k.start(),k.end(),'l') for k in re.finditer(r'len\((s|t|s0)\)',f) if k.start()>b]+[(k.start(1),k.end(1),'a') for k in re.finditer(r'\w ([+-]) ',f) if k.start()>b]
        if not T: return None
        p,q,k=r.choice(T); o=f[p:q]
        n={'v':lambda:r.choice(names+['usize(0)']),'c':lambda:f'usize({r.choice((0,1,2,5,6,7))})','o':lambda:r.choice(('<','<=','>','>=','==','!=')),'l':lambda:r.choice(['len(s)','len(t)']+names),'a':lambda:r.choice('+-')}[k]()
        f=f[:p]+n+f[q:]
    return f+m
def work(a):
    k,s=a; r=random.Random(SEED*1000003+k); C=collections.Counter(); bad=[]
    for _ in range(N):
        t=mutate(s,r)
        if t is None or t==s: continue
        q=subprocess.run([NL,'--check','/dev/stdin'],input=t,capture_output=True,text=True,timeout=60)
        if q.returncode:
            C['crash' if q.returncode<0 or 'internal' in q.stderr.lower() else 'syntax/type' if re.search(r'error\((semantic|syntax|unsupported)\)',q.stderr) else 'refused precision']+=1
            if q.returncode<0 or 'internal' in q.stderr.lower(): bad.append(('CRASH',q.stderr[:200],t))
            if 'error(precision)' in q.stderr and _%4==0:
                try: C['refused precision, one in four: '+judge4.judge(t,3000)['verdict']]+=1
                except Exception: pass
            continue
        try: v=judge4.judge(t,3000)
        except Exception as e: C['accepted, judge: '+str(e)[:12]]+=1; continue
        C['accepted '+v['verdict']]+=1
        if v['verdict']=='unsafe': bad.append((v['errors'][0]['kind'],v['errors'][0]['line'],t))
    return C,bad
if __name__=='__main__':
    L=load(); print(len(L),'programs'); T=collections.Counter(); B=[]
    with Pool(4) as p:
        for c,b in p.imap_unordered(work,list(enumerate(L)),4): T+=c; B+=b
    print(T); json.dump(B,open(f'RESULTS/mut-{SEED}.json','w')); print(len(B),collections.Counter(x[0] for x in B)); print(B[0][2] if B else '')
