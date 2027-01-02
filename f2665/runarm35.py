"""動かない腕を `assert(false)` に替える書換え。入力（c の2通りと、確保の失敗の位置）は有限で、全部を流せるので、
替えた腕が1度も動かないことは、**基準（main）が受理して作ったC** を全部の入力で動かして確かめる。だから意味は同じである。
関数は呼出しの道ごとに写しを作る（同じ関数でも、道によって動かない腕が違う）。
main_way(A, p): 書き換えた本文か、理由の文字列（'!' で始まる）を返す。"""
import re,subprocess,tempfile,os
import line35
def close(s,i):
    d=0
    for j in range(i,len(s)):
        d+=(s[j]=='{')-(s[j]=='}')
        if d==0: return j
def expand(p,deep=3,most=400):
    L=p.split('\n'); F={}
    for l in L:
        m=re.match(r'((?:export\(c\) )?)fn (\w+)\(',l)
        if m: F[m[2]]=l
    roots=[f for f in F if f=='main' or F[f].startswith('export')]; out=[]; n=[0]
    def go(f,name,stack):
        h,b=F[f].split('{',1); ok=True; o=''; i=0
        for m in re.finditer(r'\b(\w+)\(',b):
            g=m[1]
            if g not in F or g in roots or m.start()<i: continue
            o+=b[i:m.start()]; i=m.end()
            if (stack+(f,)).count(g)>=deep:
                d=1
                while d: d+=(b[i]=='(')-(b[i]==')'); i+=1
                o+='{ assert(false); u8(1) }'; continue
            n[0]+=1; new=f'{g}v{n[0]}'; o+=new+'('
            if n[0]>most or not go(g,new,stack+(f,)): return False
        b=o+b[i:]; out.append(h.replace(f'fn {f}(',f'fn {name}(',1)+'{'+b); return ok
    for f in roots:
        if not go(f,f,()): return None
    return '\n'.join([l for l in L if not re.match(r'(?:export\(c\) )?fn ',l)]+out)
def check(A,p):
    q=subprocess.run([A,'/dev/stdin'],input=p,capture_output=True,text=True); return q.returncode,q.stdout,q.stderr
def arms(l,c):   # l行の c 文字目を囲む Some(…) の腕。内側から
    R=[]
    for m in re.finditer(r'Some\((\w+)\) => \{',l):
        e=close(l,m.end()-1)
        if m.end()<=c<e: R.append((m.end(),e))
    return R[::-1]
DEAD=' assert(false); u8(1) '
def main_way(A,p):
    for deep in (2,3,4,5):
        x=expand(p,deep)
        if x is None: return '!道が多い'
        y=main_deep(A,x)
        if y[0]!='!': return y
    return y
def main_deep(A,x):
    x=line35.callable_main(x); live=set()
    for _ in range(40):
        t=x.split('\n'); cut=[]
        for _ in range(60):
            r,c,e=check(A,'\n'.join(t))
            if not r: break
            E=e.split('\n')
            if not re.search(r'P3-UNKNOWN-PROVENANCE',E[0]): return '!'+E[0][:120]
            pos=[(int(a)-1,int(b)-1) for a,b in re.findall(r'^/dev/stdin:(\d+):(\d+)-.*(?:P3-UNKNOWN|while checking this call)',e,re.M)]
            for i,k in pos:
                f=re.match(r'.*?fn (\w+)\(',t[i])[1]
                C=[(s,z) for s,z in arms(t[i],k) if (f,re.sub(r'\W+','',t[i][:s]).count('Some')) not in live]
                if C: break
            else: return '!動かない腕が見つからない '+E[0][:90]
            s,z=C[0]; cut.append((f,re.sub(r'\W+','',t[i][:s]).count('Some'),i)); t[i]=t[i][:s]+DEAD+t[i][z:]
        else: return '!終わらない'
        bad=runs(c)
        if bad is None: return '\n'.join(t)
        if not cut: return '!'+str(bad)
        # 動いた腕は、替えてはいけない腕である。最後に替えた物から1つずつ外して、やり直す
        live.add(cut[len(live)%len(cut)][:2])
    return '!見つからない'
def runs(c):
    i=[m.end() for m in re.finditer(r'^#include.*\n',c,re.M)][-1]; c=c[:i]+line35.CK+c[i:]
    with tempfile.TemporaryDirectory() as d:
        open(d+'/x.c','w').write(c); g=subprocess.run(['gcc-14','-w','-O0','-g','-fsanitize=address,undefined','-fno-sanitize-recover','x.c','-o','x'],capture_output=True,cwd=d)
        if g.returncode: return 'Cが組めない'
        for l in range(-1,12 if 'malloc(' in c else 0):
            q=subprocess.run(['./x'],capture_output=True,cwd=d,timeout=20,env={**os.environ,'LEFT':str(l)}).returncode
            if q: return q
def unroll(p):
    """回数の決まったくり返し（最後の仮引数 i が u8(0) から1ずつ、u8(K) 未満）を、K回分の束縛に開く。"""
    pat=re.compile(r'loop \(((?:\w+ = \w+, )+)(\w+) = u8\(0\)\) \{ if \(\2 < u8\((\d+)\)\) \{ continue\(((?:\w+, )+)\2 \+ u8\(1\)\); \} else \{ break (\w+); \} \}')
    n=[0]
    def one(m):
        P=[x.split(' = ') for x in m[1][:-2].split(', ')]; N=m[4][:-2].split(', '); n[0]+=1; T=n[0]
        cur={}; s='{ '
        for a,b in P: s+=f'let {a}_{T}_0 = {b}; '; cur[a]=f'{a}_{T}_0'
        for k in range(1,int(m[3])+1):
            new={}
            for (a,_),e in zip(P,N): s+=f'let {a}_{T}_{k} = {cur.get(e,e)}; '; new[a]=f'{a}_{T}_{k}'
            cur=new
        return s+cur.get(m[5],m[5])+' }'
    return pat.sub(one,p)
