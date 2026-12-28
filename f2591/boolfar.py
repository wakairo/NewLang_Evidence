"""boolが成り立たない時に、その条件が何も言わないこと。成り立たない側の値が型の端まで行く手書きの形。全部断るのが正しい。
python3 boolfar.py newlangc…"""
import sys,subprocess,tempfile,itertools
B={'n<5':'n < usize(5)','n<=m':'n <= m','n<len':'n < len(s)','n==m':'n == m','m>=n':'m >= n'}
# 条件をboolにする道：直に、returnの1つか2つの関数、くり返しのbreak、くり返しが運ぶ
A=['let b = %s;','let b = g(s, n, m, c);','let b = h(s, n, m, c);','let b = loop (i = usize(0)) { if (i >= usize(2)) { break %s; } else { unit }; continue(i + usize(1)); };','let b = loop (i = usize(0), k = %s) { if (i >= usize(2)) { break k; } else { unit }; let k2 = %s; continue(i + usize(1), k2); };','let v = Q { ok: %s, at: n }; let b = v@ok;','let v = q(s, n, m); let b = v@ok;']
F='struct Q { ok: bool, at: usize }\nfn g(s: span<read,u8>, n: usize, m: usize, c: bool) -> bool { if (%s) { return true; } else { return false; } }\nfn h(s: span<read,u8>, n: usize, m: usize, c: bool) -> bool { if (c) { return %s; } else { unit }; %s }\nfn q(s: span<read,u8>, n: usize, m: usize) -> Q { if (%s) { return Q { ok: true, at: n }; } else { return Q { ok: false, at: m }; } }\n'
D=['b','!b','if (c) { b } else { !b }','if (c) { b } else { c }','if (b) { c } else { b }','if (b || c) { true } else { false }','if (c) { true } else { b }','if (b && c) { false } else { true }','if (c) { !b } else { true }']
U=['n + usize(1)','n + m','n * usize(3)','m - n','read(element(s, n))','n - m','usize(9) / m']
W=['if (d) { let z = %s; unit } else { unit }','if (!d) { unit } else { let z = %s; unit }','if (d || c) { let z = %s; unit } else { unit }','let e = if (d) { b } else { d }; if (e || d) { let z = %s; unit } else { unit }']
MX=2**64-1
def ev(b,d,u,w,n,m,c,L):
    B_={'n<5':n<5,'n<=m':n<=m,'n<len':n<L,'n==m':n==m,'m>=n':m>=n}[b]
    D_=[B_, not B_, B_ if c else not B_, B_ if c else c, c if B_ else B_, B_ or c, True if c else B_, not(B_ and c), (not B_) if c else True][d]
    go=[D_,D_,D_ or c,(B_ if D_ else D_) or D_][w]
    if not go: return True
    return [n+1<=MX,n+m<=MX,n*3<=MX,m>=n,n<L,n>=m,m!=0][u]
V=[0,1,2,4,5,6,2**63-1,2**63,MX-1,MX]
J=[]
for a,b,d,u,w in itertools.product(range(len(A)),B,range(len(D)),range(len(U)),range(len(W))):
    if a and (d>3 or w>1 or (d>1 and w)): continue
    ok=all(ev(b,d,u,w,n,m,c,L) for n in V for m in V for c in(0,1) for L in(0,1,5,2**63-1)); J.append((a,b,d,u,w,ok))
def run(k):
    from concurrent.futures import ThreadPoolExecutor
    def one(j):
        a,b,d,u,w,ok=j; t=F.replace('%s',B[b])+f'fn f(s: span<read,u8>, n: usize, m: usize, c: bool) -> unit {{ {A[a].replace("%s",B[b])} let d = {D[d]}; {W[w]%U[u]} }}\nfn main() -> unit {{ unit }}\n'
        with tempfile.NamedTemporaryFile('w',suffix='.nl') as h:
            h.write(t); h.flush(); return j,subprocess.run([k,'--check',h.name],capture_output=True).returncode==0,t
    r={'悪を断る':0,'!!! 誤受理':0,'良を受理':0,'良を断る':0}
    with ThreadPoolExecutor(4) as ex:
        for (_,b,d,u,w,ok),a,t in ex.map(one,J):
            r['良を受理' if ok and a else '良を断る' if ok else '!!! 誤受理' if a else '悪を断る']+=1
            if a and not ok and r['!!! 誤受理']<2: print(t)
    print(k,r)
for k in sys.argv[1:]: run(k)
