# 1つの関数を、違う条件の下で2回呼ぶ。片方だけなら断る呼出しが、2回の形で通ったら、もう一方の答えを使い回している
#   python3 twoconds.py newlangc [調べる版…]   1つ目で単独の呼出しの答えを決める
import itertools,subprocess,sys,collections,tempfile,os
from concurrent.futures import ThreadPoolExecutor
K=sys.argv[1:]
BODY={   # 定義は単独でも正しい。呼ぶ側の事実で変わるのは結果だけ
'区間を探す':'loop (i = a) { if (i >= b) { break i; } else { unit }; if (i >= len(s)) { break i; } else { unit }; if (read(element(s, i)) == u8(7)) { break i; } else { unit }; continue(i + usize(1)); }',
'数えて返す':'loop (i = a, k = usize(0)) { if (i >= b) { break k; } else { unit }; if (i < len(s) && read(element(s, i)) == u8(0)) { continue(i + usize(1), k + usize(1)); } else { continue(i + usize(1), k); } }',
'等しいで止まる':'if (a > b) { return b; } else { unit }; loop (i = a) { if (i == b) { break i; } else { unit }; if (i < len(s)) { store(element(s, i), u8(1)); } else { unit }; continue(i + usize(1)); }',
'差を返す':'let r = loop (i = a) { if (i >= b) { break i; } else { unit }; continue(i + usize(1)); }; r - a',
'下がる':'loop (i = b) { if (i <= a) { break i; } else { unit }; if (i <= len(s) && read(element(s, i - usize(1))) == u8(3)) { break i; } else { unit }; continue(i - usize(1)); }',
'小さい方':'if (a < b) { a } else { b }',
'途中で戻る':'loop (i = a) { if (i >= b) { return i; } else { unit }; if (i < len(s) && read(element(s, i)) == u8(7)) { return i; } else { unit }; continue(i + usize(1)); }',
'余り':'if (b == usize(0)) { a } else { a % b }',
}
COND=['true','n <= len(s)','m <= len(s)','n < len(s)','m <= n && n <= len(s)','n <= m && m <= len(s)','n <= m','m <= n','m < len(s) && n < len(s)']
ARGS=['usize(0), n','usize(0), m','m, n','n, m','n, len(s)','usize(0), len(s)']
USE=['','let z = element(s, r); unit;','let z = n - r; unit;','if (r > usize(0)) { let z = element(s, r - usize(1)); unit } else { unit };']
def prog(b,calls):
    o=f'fn g(s: span<write,u8>, a: usize, b: usize) -> usize {{ {BODY[b]} }}\nfn f(s: span<write,u8>, n: usize, m: usize) -> unit {{\n'
    for c,a,u in calls:
        w='let r = g(s, %s); %s unit'%(ARGS[a],USE[u].replace('let z = element(s, r)','let z = read(element(s, r))').replace('element(s, r - usize(1))','read(element(s, r - usize(1)))'))
        o+=f'    if ({COND[c]}) {{ {w} }} else {{ unit }};\n'.replace('if (true)','if (n == n)')
    return o+'    unit\n}\nfn main() -> unit { unit }\n'
D=tempfile.mkdtemp()
def ok(k,b,calls):
    p=f'{D}/{os.getpid()}-{hash((k,b,tuple(calls)))}.nl'; open(p,'w').write(prog(b,calls))
    q=subprocess.run([k,'--check',p],capture_output=True,text=True); os.unlink(p); return q.returncode==0,q.stderr
if __name__=='__main__':
    ex=ThreadPoolExecutor(4); S={}
    keys=[(b,(c,a,u)) for b in BODY for c in range(len(COND)) for a in range(len(ARGS)) for u in range(len(USE))]
    R=collections.Counter(); 
    for (b,x),(r,e) in zip(keys,ex.map(lambda t:ok(K[0],t[0],[t[1]]),keys)): S[b,x]=r; R[b,r]+=1; R[('理由',e[e.find('[')+1:e.find(']')])]+=not r
    print(dict(R))
    import random; rnd=random.Random(5); jobs=[]
    for b in BODY:
        good=[x for (c,x) in keys if c==b and S[b,x]]; bad=[x for (c,x) in keys if c==b and not S[b,x]]
        # 引数が同じで条件だけ違う組を先に
        pairs=[(g,h) for g in good for h in bad if g[1]==h[1] and g[2]==h[2]]; rnd.shuffle(pairs); jobs+=[(b,p,False) for p in pairs[:90]]
        for _ in range(60):
            if good and bad: jobs.append((b,(rnd.choice(good),rnd.choice(bad)),False))
            if good: jobs.append((b,(rnd.choice(good),rnd.choice(good)),True))
    for k in K:
        C=collections.Counter()
        for (b,p,want),(r,e) in zip(jobs,ex.map(lambda j:ok(k,j[0],list(j[1])),jobs)):
            C['!!! 受理' if r and not want else '断る' if not want else '良を受理' if r else '良を断る']+=1
            if r and not want and C['!!! 受理']<4: print(k,b,p)
        print(k,dict(C))
