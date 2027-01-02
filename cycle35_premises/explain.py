"""段3で新しく通る本を、意味を変えない書換えで説明する（線の1）。usage: F2665=Fの道具 explain.py 基準 候補 集合…"""
import sys,subprocess,collections
sys.path.insert(0,__import__('os').environ['F2665']); A,B=sys.argv[1:3]; S=sys.argv[3:]; sys.argv=['x',B]
import stage35,deadarm35; sys.argv=['x',A,B]; import runarm35
from concurrent.futures import ThreadPoolExecutor as E
def ck(k,p):
    q=subprocess.run([k,'--check','/dev/stdin'],input=p,capture_output=True,text=True); return q.returncode,q.stderr.split('\n')[0]
def one(t):
    a=ck(A,t[1])
    if not a[0] or not ck(B,t[1])[0]==0: return
    c=a[1].split('[')[1].split(']')[0]
    if not ck(A,deadarm35.rewrite(t[1]))[0]: return t[0],c,'None の腕を消す'
    u=runarm35.unroll(t[1])
    if u!=t[1] and not ck(A,u)[0]: return t[0],c,'くり返しを開く'
    w=runarm35.main_way(A,u)
    if w[0]!='!': return t[0],c,'動かない腕を消す' if u==t[1] else 'くり返しを開き、動かない腕を消す'
    open('/tmp/bad_'+t[0]+'.nl','w').write(t[1]); return t[0],c,w
n=collections.Counter(); tot=0
for s in S:
  P=stage35.load(s); tot+=len(P)
  with E(4) as ex:
    for x in ex.map(one,P):
        if x: n[x[1:]]+=1; x[2][0]=='!' and print(*x)
print(tot,'本'); [print(v,*k) for k,v in n.most_common()]
