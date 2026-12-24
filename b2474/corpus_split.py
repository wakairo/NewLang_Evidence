"""For every stopped input: check each path (all IFs resolved, source-level) on the unmodified compiler."""
import csv,sys,re,random,subprocess,os,tempfile,collections,json
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,'/home/user/w/p'); from spec import block
W='/home/user/w'; N=os.environ.get('N',W+'/base/build/newlangc'); part,parts=int(sys.argv[1]),int(sys.argv[2]); LIM=int(sys.argv[3])
IF=re.compile(r'if \(b\d+_\) ')
def paths(s,choose):
    """resolve outermost-first; choose() gives the next bit"""
    pos=0
    while True:
        m=IF.search(s,pos)
        if not m: return s
        a=m.end(); b=block(s,a); e=block(s,b+6)
        s=s[:m.start()]+(s[a:b] if choose() else s[b+6:e])+s[e:]; pos=m.start()
def allpaths(s,lim):
    out=[]; st=[[]]
    while st:
        pre=st.pop(); used=[]
        def ch():
            i=len(used); c=pre[i] if i<len(pre) else True; used.append(c); return c
        out.append(paths(s,ch))
        for i in range(len(pre),len(used)): st.append(used[:i]+[False])
        if len(out)>lim: return None
    return out
def chk(src):
    with tempfile.NamedTemporaryFile('w',suffix='.nl',dir='/dev/shm') as f:
        f.write(src); f.flush(); r=subprocess.run([N,'--check',f.name],capture_output=True)
    if r.returncode==0: return 'ok'
    m=re.search(rb"error\(([^)]+)\)\[([^\]]+)\]",r.stderr); return m[2].decode() if m else 'crash'
def one(r):
    s=open(f"{W}/archive/cycle7/b-frozen-inputs/corpus/{r['seed'][:2]}/{r['seed']}.nl").read()
    ps=allpaths(s,LIM); full=ps is not None
    if not full:
        rnd=random.Random(int(r['seed'])); ps=[paths(s,lambda:rnd.random()<.5) for _ in range(LIM//2)]
    c=collections.Counter(chk(p) for p in ps)
    return r['seed'],r['expected'],r['outcome'],full,len(ps),dict(c)
R=[r for r in csv.DictReader(open(W+'/r-base/results.tsv'),delimiter='\t') if r['outcome'] in('check-stop','bad-other')][part::parts]
with ThreadPoolExecutor(4) as ex: json.dump(list(ex.map(one,R)),open(f'{W}/p/cs{part}.json','w'))
