import sys,subprocess,re,hashlib,os,collections
from concurrent.futures import ThreadPoolExecutor as T
b=sys.argv[1];fs=[l.strip() for l in open(sys.argv[2])]
def one(f):
    t=open(f,errors='replace').read(); lib='export(c)' in t
    if not lib and not re.search(r'\bfn main\(',t): return f,None,None,''
    o='/tmp/cwt/e'+hashlib.md5(f.encode()).hexdigest()[:14]
    a=subprocess.run([b,'--check',f],capture_output=True).returncode
    r=subprocess.run([b,*(['--emit-c-library',o] if lib else ['--emit-c17-to',o+'.c']),f],capture_output=True,text=True,errors='replace')
    for x in('.c','.h'):
        if os.path.exists(o+x): os.unlink(o+x)
    return f,a,r.returncode,r.stderr.split('\n')[0][-150:]
C=collections.Counter();n=0
with T(4) as e:
    for f,a,c,m in e.map(one,fs):
        C[a,c]+=1
        if a is not None and (a==0)!=(c==0):
            n+=1
            if "another type" not in m: print(f,a,c,m)
print(C,n)
