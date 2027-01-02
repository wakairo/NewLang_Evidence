import subprocess,glob,time,concurrent.futures as cf
F=sorted(glob.glob('/tmp/p/old/**/*.nl',recursive=True))+sorted(glob.glob('/tmp/u/w/*.nl'))
def one(b,f):
    t=time.time()
    try: r=subprocess.run([b,'--check',f],capture_output=True,timeout=20).returncode
    except subprocess.TimeoutExpired: r='T'
    return r,time.time()-t
res={}
for n,b in(('needed','/tmp/new/b/newlangc'),('always','/tmp/new/b-always/newlangc')):
    with cf.ThreadPoolExecutor(4) as ex: res[n]=list(ex.map(lambda f:one(b,f),F))
    print(n,len(F),'accepted',sum(r[0]==0 for r in res[n]),'sum %.1fs max %.2fs'%(sum(r[1] for r in res[n]),max(r[1] for r in res[n])))
D=[(f,a[0],b[0]) for f,a,b in zip(F,res['needed'],res['always']) if a[0]!=b[0]]
print('differ',len(D)); [print(*x) for x in D[:20]]
w=sorted(((b[1]-a[1],a[1],b[1],f) for f,a,b in zip(F,res['needed'],res['always'])),reverse=True)[:6]
[print('%.2f %.2f %.2f %s'%x) for x in w]
