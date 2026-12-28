# 特別な経路のくり返しを持つ公開プログラムの字句を変えて、見分けの漏れを探す
import subprocess,os,sys,re,random,collections,tempfile
from concurrent.futures import ThreadPoolExecutor
K='/tmp/v9l-b/newlangc'; B='/tmp/v0-b/newlangc'; N=int(sys.argv[1]); R=random.Random(int(sys.argv[2]))
fs=[d+'/'+f for d in('/tmp/trk','/tmp/pool') for f in sorted(os.listdir(d))]
fs=[f for f in fs if b'loop' in open(f,'rb').read()]
def shaped(f): return f if b'SHAPED' in subprocess.run([K,'--check',f],capture_output=True).stderr else None
with ThreadPoolExecutor(4) as p: S=[f for f in p.map(shaped,fs) if f]
T=re.compile(r'\w+|\s+|==|!=|<=|>=|->|=>|::|.',re.S)
def mut(t):
    t=T.findall(t); W=[i for i,x in enumerate(t) if not x.isspace()]
    for _ in range(R.choice([1,1,2,3])):
        i,j=R.choice(W),R.choice(W); k=R.random()
        if k<.35 and t[i].isdigit(): t[i]=str(R.choice([0,1,2,3,7]))
        elif k<.6: t[i]=t[j]
        elif k<.8: t[i]=''
        else: t[i]=t[i]+' '+R.choice(['usize(1)','let q9 = usize(1);','unit','+ usize(1)','loop (z9 = usize(0)) { break z9; };','== usize(2)'])
    return ''.join(t)
J=[mut(open(R.choice(S)).read()) for _ in range(N)]
def one(t):
    with tempfile.NamedTemporaryFile('w',suffix='.nl') as h:
        h.write(t); h.flush(); a=subprocess.run([K,'--check',h.name],capture_output=True); b=subprocess.run([B,'--check',h.name],capture_output=True)
    e=[l for l in a.stderr.split(b'\n') if not l.startswith((b'LEAK',b'SHAPED'))]
    return t,b'LEAK' in a.stderr,b'SHAPED' in a.stderr,a.returncode,b.returncode,e==b.stderr.split(b'\n')
c=collections.Counter(形=len(S))
with ThreadPoolExecutor(4) as p:
    for t,l,s,x,y,same in p.map(one,J):
        c['n']+=1; c['見分けた']+=s; c['漏れ']+=l; c['受理']+=not x; c['合否違う']+=x!=y; c['診断違う']+=not same
        if l or x!=y: open(f'/tmp/w/leak-{c["n"]}.nl','w').write(t)
print(dict(c))
