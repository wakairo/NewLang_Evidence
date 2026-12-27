import subprocess,os,re,glob,concurrent.futures as cf,collections
F=[f for f in glob.glob('/tmp/w/tests/**/*.nl',recursive=True) if 'evidence' not in f]+glob.glob('/tmp/w/examples/*.nl')
def r(f,l):
    try: q=subprocess.run(['/tmp/b0/newlangc','--check',f],capture_output=True,timeout=60,env={**os.environ,'OPS':l,**({'OPSA':'1'} if l=='3' else {})})
    except subprocess.TimeoutExpired: return 'time'
    m=re.search(rb'\[([A-Z0-9-]+)\]',q.stdout+q.stderr); return 'ok' if q.returncode==0 else (m[1].decode() if m else 'x')
def g(f): return f,[r(f,l) for l in '0123']
with cf.ThreadPoolExecutor(8) as p: R=list(p.map(g,F))
print(len(R)); c=collections.Counter()
for f,x in R:
    for l in 1,2,3:
        if x[l]!=x[0]: c[(l,x[0]=='ok',x[l]=='ok')]+=1
    if x[3]!=x[0]: print(f[13:],x)
print('(level, 前は受理, 後は受理)',c)
