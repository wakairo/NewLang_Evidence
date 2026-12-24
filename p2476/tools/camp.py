import sys,subprocess,tempfile,pathlib,collections
sys.argv,(lo,hi)=[sys.argv[0]],map(int,sys.argv[1:3])
sys.path.insert(0,'/home/user/p2476/tests/p2476'); import run as R
c=collections.Counter()
def x(a): return subprocess.run(a,capture_output=True,text=True,timeout=60)
with tempfile.TemporaryDirectory() as d:
    f=f'{d}/a.nl'
    for s in range(lo,hi):
        p=R.Local(s); open(f,'w').write(p.program())
        k=x(['/tmp/b-base/newlangc','--check',f]).returncode; k2=x(['/tmp/b-p2476/newlangc','--check',f]).returncode
        b=x(['/tmp/b-base/newlangc',f]).returncode; o=x(['/tmp/b-p2476/newlangc',f])
        c['check',k,k2]+=1; c['c17 base',b]+=1; c['c17 cand',o.returncode]+=1
        if o.returncode: continue
        open(f'{d}/a.c','w').write(R.observed(o.stdout,p.fields,p.links,len(p.state)))
        h=('gcc-14','clang-23')[s%2]; lv=('-O2','-O0')[s//2%2]
        q=x([h,'-std=c17','-Wall','-Wextra','-Wpedantic','-Werror',lv,f'{d}/a.c','-o',f'{d}/a']); assert not q.returncode,(s,q.stderr)
        assert x([f'{d}/a']).stdout==p.expected(),s
        c['equal']+=1
print(lo,hi,dict(c))
