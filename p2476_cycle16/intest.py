import subprocess,os,re,json,collections,glob
from concurrent.futures import ThreadPoolExecutor as E
from rw import rewrite
R='/home/user/NewLang_Compiler/';C='/home/user/w/x_u16/newlangc'
T={open(R+f,'rb').read() for f in subprocess.run(['git','ls-files','*.nl'],capture_output=True,text=True,cwd=R).stdout.split()}
def run(p,sup,*a):
    try:r=subprocess.run([C,*a,p],capture_output=True,text=True,errors='replace',env={'NLSUP':sup,'NLROUTE':'1'},timeout=120)
    except subprocess.TimeoutExpired:return 99,'TIMEOUT',''
    m=re.search(r'error\(\w+\)\[([^]]+)\]',r.stderr);return r.returncode,m[1] if m else '-',''.join(re.findall(r'ROUTE (\w+) ok',r.stderr)[:1])
who=collections.defaultdict(set)
for l in open('/home/user/w/inl16.log',errors='replace'):
    a=l.rstrip('\n').split('\t')
    if len(a)>1:
        m=re.search(r'/src/tests/([\w/]+?\.py)|/b/(p\d+\w*|\w+_test)',' '.join(a[1:]));who[a[0]].add((m[1] or m[2]) if m else '?')
def one(p):
    b=open(p,'rb').read()
    if b in T:return None
    o=run(p,'0')
    if not o[2] and b'LiveTail' not in b:return None
    n=run(p,'30');t=b.decode(errors='replace');q='';rw=None
    if n[0]!=0:
        r=rewrite(t) if 'LiveTail' in t else 'struct Unrelated { value: u8 } '+t
        if r:
            q='rw/in_'+os.path.basename(p);open(q,'w').write(r);rw=run(q,'30')
    return os.path.basename(p)[:-3],sorted(who[os.path.basename(p)[:-3]]),o,n,rw
fs=sorted(glob.glob('/home/user/w/inl16/*.nl'))
with E(4) as e:X=[x for x in e.map(one,fs) if x]
json.dump(X,open('intest.json','w'),indent=0)
dep=[x for x in X if x[2][0]==0 and x[3][0]!=0]
print(len(fs),len(X),'dependents',len(dep))
print(collections.Counter((x[3][1],x[4] and x[4][:2]) for x in dep))
