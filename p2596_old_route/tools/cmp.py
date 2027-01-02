"""usage: cmp.py OLD NEW LIST... : exit, diagnostics and C of both, three ways. -> /tmp/o/diff.tsv"""
import subprocess,sys,collections as C,concurrent.futures as F,re,tempfile,os
A,B=sys.argv[1:3]
def r(b,o,f):
    with tempfile.TemporaryDirectory(dir='/dev/shm') as t:
        if o=='lib': c=[b,'--emit-c-library',t+'/x',f]
        elif o=='check': c=[b,'--check',f]
        else: c=[b,f]
        try: q=subprocess.run(c,capture_output=True,timeout=90)
        except subprocess.TimeoutExpired: return 'T',b'',b''
        out=q.stdout
        if o=='lib': out=b''.join(open(t+'/'+x,'rb').read() for x in sorted(os.listdir(t)))
        return q.returncode,q.stderr,out
def code(e):
    m=re.search(rb'(?<!note)\[([A-Z0-9-]+)\]',e); return m[1].decode() if m else '-'
def one(f): return f,[(o,r(A,o,f),r(B,o,f)) for o in os.environ.get('MODES','check,c,lib').split(',')]
fs=[l for L in sys.argv[3:] for l in open(L).read().split('\n') if l]
c=C.Counter()
with open(os.environ.get('OUT','/tmp/o/diff.tsv'),'w') as w, F.ThreadPoolExecutor(4) as p:
    for f,x in p.map(one,fs):
        for o,a,b in x:
            k='same' if a==b else 'EXIT' if a[0]!=b[0] else 'code' if code(a[1])!=code(b[1]) else 'text' if a[1]!=b[1] else 'C'
            c[o,k]+=1
            if a[0]==0: c[o,'ok']+=1
            if k!='same': print(o,k,a[0],b[0],code(a[1]),code(b[1]),f,sep='\t',file=w)
for k in sorted(c): print(k,c[k])
