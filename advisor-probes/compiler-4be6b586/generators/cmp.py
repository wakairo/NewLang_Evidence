import subprocess,sys,os,glob,hashlib,tempfile,time,re,collections
from concurrent.futures import ThreadPoolExecutor
OLD,NEW='/tmp/w/b-077e340f/newlangc','/tmp/w/b-4be6b586/newlangc'
def front(n,f,d,tag):
    t=time.time()
    try: r=subprocess.run([n,'--check',f],capture_output=True,text=True,timeout=60)
    except subprocess.TimeoutExpired: return ('TIMEOUT','',60)
    ms=time.time()-t
    if r.returncode:
        m=re.search(r'error\((\w+)\)\[([^\]]+)\]',r.stderr+r.stdout); return ('CHECK',m.group(1)+':'+m.group(2) if m else (r.stderr+r.stdout)[:80],ms)
    o=f'{d}/{tag}.c'; r=subprocess.run([n,'--emit-c17-to',o,f],capture_output=True,text=True)
    if r.returncode or not os.path.exists(o): return ('C17',(r.stderr+r.stdout)[:110].replace('\n',' '),ms)
    return ('EMIT',o,ms)
def native(o,d):
    F=['gcc-14','-std=c17','-w']
    for i,fl in enumerate((['-O2'],['-O1','-fsanitize=address,undefined','-fno-sanitize-recover'])):
        if subprocess.run(F+fl+[o,'-o',f'{d}/x{i}'],capture_output=True).returncode: return 'GCCFAIL'
    res=[]
    for i in 0,1:
        try: res.append(subprocess.run([f'{d}/x{i}'],capture_output=True,timeout=20).returncode)
        except subprocess.TimeoutExpired: res.append('TO')
    return res
def one(f):
    with tempfile.TemporaryDirectory() as d:
        a=front(OLD,f,d,'a'); b=front(NEW,f,d,'b'); n=None
        if b[0]=='EMIT':
            same=a[0]=='EMIT' and open(a[1]).read()==open(b[1]).read()
            n='sameC' if same and '--all' not in sys.argv else native(b[1],d)
        g=lambda x:'EMIT' if x[0]=='EMIT' else x[0]+' '+x[1]
        return f,g(a),g(b),n,a[2],b[2]
fs=sorted(sum((glob.glob(p+'/**/*.nl',recursive=True) if os.path.isdir(p) else [p] for p in sys.argv[1:] if p!='--all'),[]))
with ThreadPoolExecutor(4) as e: R=list(e.map(one,fs))
for r in R: print('|'.join(map(str,(os.path.relpath(r[0],'/tmp/w/probes/advisor-probes'),r[1],r[2],r[3],f'{r[4]:.2f}',f'{r[5]:.2f}'))))
