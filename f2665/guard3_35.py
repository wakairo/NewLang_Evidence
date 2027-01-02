"""段3（#2596）の守りを1つずつ外し、after35（呼んだ後）、nest、fin、own、悪い前提の例、Pの試験が気付くかを見る。
usage: guard3_35.py Pのguards.py 基準 ソースの木 組み立て 番号…   （組み立ては NEWLANG_SUMMARY_ENTRIES=always、-Werror無し）"""
import sys,subprocess,re,os,collections
P,A,W,B=sys.argv[1:5]; I=[int(x) for x in sys.argv[5:]]; HERE=os.path.dirname(os.path.abspath(__file__))
src=open(P).read(); ns={}; i=src.index('M=['); j=src.index('only=sys.argv'); exec(src[i:j],ns); M=ns['M']
M+=[eval(x) for x in re.findall(r"^M\.append\((.*)\)$",src,re.M)]
if os.path.exists(HERE+'/guard3_more.py'): exec(open(HERE+'/guard3_more.py').read(),{'M':M})
sys.argv=['x',B+'/newlangc']; sys.path.insert(0,HERE); import stage35,after35
from concurrent.futures import ThreadPoolExecutor
def ck(k,p): q=subprocess.run([k,'--check','/dev/stdin'],input=p,capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]',q.stderr); return q.returncode,m and m[1]
S=[('after',[(f'after{i}',after35.prog(i)) for i in range(300000,301500)])]+[(w,stage35.load(w)) for w in('nest:100000:500','fin:100000:300','py:apart35','py:pick35','end:100000:150')]
S+=[('悪',[t for w in('premise','rights','neg','py:hand35') for t in stage35.load(w) if '悪' in t[0].split('/')])]
base={}
def prep():
    with ThreadPoolExecutor(4) as e:
        for w,L in S:
            for t,r in zip(L,e.map(lambda t:ck(A,t[1]),L)): base[t[0]]=r
if __name__=='__main__':
    prep()
    for n in I:
        if n>=len(M): continue
        nm=M[n][0]; E=M[n][1] if isinstance(M[n][1],list) else [M[n][1:]]; old={}; bad=None
        for f,a,b in E:
            p=W+'/src/'+f; s=open(p).read(); old.setdefault(p,s)
            if s.count(a)!=1: bad=(a[:60],s.count(a))
            open(p,'w').write(s.replace(a,b))
        if bad:
            for p,s in old.items(): open(p,'w').write(s)
            print(n,nm,'!! 数',bad,flush=True); continue
        try:
            q=subprocess.run(['ninja','-C',B,'newlangc'],capture_output=True,text=True)
            if q.returncode: print(n,nm,'!! 組めない',[l for l in q.stdout.split('\n') if 'error' in l][:2],flush=True); continue
            out=[]
            for w,L in S:
                with ThreadPoolExecutor(2) as e: R=list(e.map(lambda t:ck(B+'/newlangc',t[1]),L))
                c=collections.Counter(); ex={}
                for t,r in zip(L,R):
                    o=base[t[0]]
                    if (o[0]==0)!=(r[0]==0): k=('新受理 '+str(o[1])) if r[0]==0 else '失う '+str(r[1]); c[k]+=1; ex.setdefault(k,t[0])
                    elif r[0] not in(0,3,4): c['落ちる %d'%r[0]]+=1
                if c: out.append(f'{w.split(":")[0]} '+str({k:(v,ex.get(k)) for k,v in c.items()}))
            t=subprocess.run(['python3','-B','tests/p2596/shown.py','gcc-14','none',B+'/newlangc'],cwd=W,capture_output=True,text=True)
            print(n,nm,'| P試験',t.returncode,t.stderr.strip().split('\n')[-1][:90],'|',' ; '.join(out) or '差なし',flush=True)
        finally:
            for p,s in old.items(): open(p,'w').write(s)
