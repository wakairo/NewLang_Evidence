# 専用の経路に当たる .nl の main を、Cへ公開する関数や、ふつうの関数に替えた時、checkが通ってCにならない例を数える。
#   python3 specialexport.py 種の一覧 newlangc…
import sys,re,subprocess,tempfile,os,collections
from concurrent.futures import ThreadPoolExecutor
S=[l.split()[2] for l in open(sys.argv[1])]; K=sys.argv[2:]
def forms(t):
    b=re.sub(r'\bfn main\s*\(\s*\)',r'fn zz()',t,count=1)
    yield 'export',b.replace('fn zz()','export(c) fn zz()'),1
    yield 'inner+export',b+'\nexport(c) fn yy(n: usize)->usize { zz(); n }\n',1
    yield 'inner+main',b+'\nfn main()->unit { zz(); unit }\n',0
    yield 'main+export',t+'\nexport(c) fn yy(n: usize)->usize { n }\n',1
    yield 'main+rec',t+'\nstruct Zn { next: Option<ptr<Zn>>, v: u8 }\n',0
def one(p):
    r=[]
    for n,t,lib in forms(open(p).read()):
        for k in K:
            with tempfile.TemporaryDirectory() as d:
                open(d+'/i.nl','w').write(t); f=lambda *o:subprocess.run([k,*o,'i.nl'],cwd=d,capture_output=True,text=True); c=f('--check')
                if c.returncode: r.append((n,k,'x' if c.returncode>0 else 'CRASH','')); continue
                e=f(*(['--emit-c-library','u'] if lib else ['--emit-c17-to','u.c'])); m=re.search(r'\[([\w-]+)\]: (.{0,60})',e.stderr)
                if e.returncode: r.append((n,k,'Cにならない',m and m[0])); continue
                q=subprocess.run(['gcc-14','-std=c17','-w','-fsyntax-only','u.c'],cwd=d,capture_output=True,text=True); r.append((n,k,'OK' if not q.returncode else 'CCFAIL',''))
    return p,r
if __name__=='__main__':
    c=collections.Counter()
    for p,r in ThreadPoolExecutor(4).map(one,S):
        for n,k,v,m in r: c[n,k,v,m]+=1; os.environ.get('V') and v in('Cにならない','CCFAIL') and k==K[-1] and 'mixed' not in m and print(p,n,m)
    for k,v in sorted(c.items(),key=str): print(*k,v)
