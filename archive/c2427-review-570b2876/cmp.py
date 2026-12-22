import sys; sys.argv=['x','','','0','0']
exec(open('/tmp/ev/f/fuzz.py').read().split("if __name__")[0])
import re
def chk(N,p): return subprocess.run([N,p],capture_output=True,text=True)
def j(s):
    g=G(s).make(); bad=set()
    for z in ALL: bad|=run(g,z)[2]
    p=f'/tmp/ev/f/q{s}.nl'; open(p,'w').write(src(g)); a=chk('/tmp/b/newlangc',p); b=chk('/tmp/nb/newlangc',p); os.remove(p)
    return s,bool(bad),a.returncode,b.returncode,b.stderr[:230]
with ThreadPoolExecutor(4) as ex: R=list(ex.map(j,range(0,1500)))
print('main->cand', collections.Counter((r[2],r[3]) for r in R)); print('regressions',[r for r in R if r[2]==0 and r[3]!=0][:5])
for r in R:
    if not r[1] and r[3]==3 and 'semantic' in r[4] or r[3]==4: print(r); print(G(r[0]).make().body)
