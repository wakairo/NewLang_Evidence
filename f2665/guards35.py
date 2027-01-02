"""守りの棚卸し（#2687）。守りを1つずつ外し、固定した集合（フォルダの .nl）の合否と断る理由が、元とどう変わるかを見る。
usage: guards35.py ソースの木 組み立て 集合のフォルダ [番号…]
  受理になった物は、元の断り方と一緒に数え、ASan+UBSan で動かす。理由が変わった物は「元の理由→今の理由」で数える（別の守りが先に見る）。"""
import sys,subprocess,os,glob,collections,re,json
from concurrent.futures import ThreadPoolExecutor
H=os.path.dirname(os.path.abspath(__file__)); A=sys.argv[1:]; W,B,D=A[:3]; sys.argv=['x','a','b']; F=W+'/src/semantic_check.c'
src=open(H+'/mutloop34.py').read(); M1=eval(src[src.index('M={')+2:src.index('\n}\n')+2])
i=open(H+'/mutissue35.py').read(); M2=eval(i[i.index('M=[')+2:i.index("(None" if 0 else "('中身 前の中身を")]+']')
M=[('L'+k,d,a,b) for k,(d,a,b) in M1.items()]+[('I%d'%n,d,a,b) for n,(d,a,b) in enumerate(M2,1)]
P=sorted(glob.glob(D+'/*.nl'))
def chk(k,f):
    q=subprocess.run([k,'--check',f],capture_output=True,text=True); g=q.stderr; return q.returncode,(g[g.find('[')+1:g.find(']')] if '[' in g else '') if q.returncode else ''
def go(k):
    with ThreadPoolExecutor(4) as e: return list(e.map(lambda f:chk(k,f),P))
if __name__=='__main__':
    import run
    s=open(F).read(); subprocess.run(['ninja','-C',B,'newlangc'],capture_output=True); base=go(B+'/newlangc'); print('元',len(P),collections.Counter(r[0] for r in base),flush=True)
    for n,d,a,b in M:
        if A[3:] and n not in A[3:]: continue
        if s.count(a)!=1: print(n,d,'場所が',s.count(a),flush=True); continue
        try:
            open(F,'w').write(s.replace(a,b)); q=subprocess.run(['ninja','-C',B,'newlangc'],capture_output=True,text=True)
            if q.returncode: print(n,d,'組めない',[l for l in q.stdout.split('\n') if 'error' in l][:2],flush=True); continue
            k=B+'/newlangc'; r=go(k); up=[(f,x) for f,x,y in zip(P,base,r) if x[0] and not y[0]]; dn=[(f,y) for f,x,y in zip(P,base,r) if not x[0] and y[0]]
            ch=collections.Counter((x[1]+'→'+y[1]) for x,y in zip(base,r) if x[0] and y[0] and x[1]!=y[1]); ex={}
            for f,x,y in zip(P,base,r):
                if x[0] and y[0] and x[1]!=y[1]: ex.setdefault(x[1]+'→'+y[1],os.path.basename(f))
            with ThreadPoolExecutor(4) as e: R=list(e.map(lambda u:run.run(k,open(u[0]).read())[3][:60],up[:60]))
            print(n,d,'｜新しく受理',len(up),collections.Counter(x[1] for _,x in up).most_common(4),[os.path.basename(f) for f,_ in up[:3]],'動かすと',collections.Counter(x.split(' ')[0] for x in R),'｜減った',len(dn),collections.Counter(y[1] for _,y in dn).most_common(3),'｜理由が変わった',ch.most_common(5),list(ex.items())[:3],flush=True)
        finally: open(F,'w').write(s)
    subprocess.run(['ninja','-C',B,'newlangc'],capture_output=True)
