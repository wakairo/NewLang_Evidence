"""順4：持ち主の入った直和を返す関数。どの変種にどの番号が入るかを、出口（早い return・腕・くり返しの break）と、合流した1つの値の両方で運ぶ。
呼ぶ側は match で受け、変種ごとに番号を配列の番号に使う／新しい根の中身を使う／前の根を使う。正解は全部の道を数えて付ける。
usage: tagown36.py [-nN] コンパイラ…   tagown36.py show 番号"""
import sys,subprocess,itertools,collections
from concurrent.futures import ThreadPoolExecutor
OP='Option<ptr<N>>'
H=f'struct N {{ k: u8, next: {OP} }}\nstruct Own {{ r: ptr<N>, a: Allocation, d: LifetimeDomain, n: u8 }}\nsum Cab {{ Less(u8), Here(Own), More(Own), }}\n'
AT=lambda o:f'let t = Array<u8,4> {{ u8(1), u8(2), u8(3), u8(4) }}; let z9 = loan_read(t) {{ |zz| read(element(array_span(zz), usize({o}))) }}; '
DE='let e = loan_exclusive_read(d) { |z| destroy(r, z) }; '
def way(w):   # w=(変種, 番号, 根) -> 文, 値
    t,n,q=w; num={'3':'u8(3)','9':'u8(9)','v':'v'}[n]
    if t=='L': return DE+'deallocate(a, erase_slot<N>(e)); finalize_domain(d); ',f'Cab::Less({num})'
    s='' if q=='old' else DE+f'let m = loan_read(d) {{ |z| initialize(e, N {{ k: {"u8(3)" if q=="new3" else "u8(9)"}, next: {OP}::None }}, z) }}; '
    return s,f'Cab::{"Here" if t=="H" else "More"}(Own {{ r: {"r" if q=="old" else "m"}, a: a, d: d, n: {num} }})'
W=[('L',n,'') for n in '39v']+[(t,n,q) for t in 'HM' for n in '39v' for q in('old','new3','new9')]
SH={'早いreturn':lambda A,B:f'if (c) {{ {A[0]}return {A[1]}; }} else {{ unit }}; {B[0]}{B[1]}','腕':lambda A,B:f'if (c) {{ {A[0]}{A[1]} }} else {{ {B[0]}{B[1]} }}',
 '合流した値':lambda A,B:f'let y = if (c) {{ {A[0]}{A[1]} }} else {{ {B[0]}{B[1]} }}; y',
 'matchの腕のreturn':lambda A,B:f'let l = if (c) {{ Option<u8>::Some(v) }} else {{ Option<u8>::None }}; match l {{ None => {{ unit }}, Some(u) => {{ {A[0]}return {A[1]}; }}, }}; {B[0]}{B[1]}'}
US=['なし','番号 L','番号 H','番号 M','中身 H','中身 M','前の根 H','前の根 M','変種 L は来ない']
L=[(s,a,b,u,v,c) for s in SH for a in W for b in W if a<b or a==b for u in US for v in(3,9) for c in('c','真')]
def text(x):
    s,a,b,u,v,c=x; A,B=way(a),way(b)
    f=f'fn f(o: Own, v: u8, c: bool) -> Cab {{ let Own {{ r, a, d, n }} = o; {SH[s](A,B)} }}\n'
    def arm(t,o):
        us=''
        if u=='番号 '+t: us=AT('n')
        if u=='中身 '+t: us='let k = loan_read(d) { |t| let y = ref_from_ptr(read, r, t); read(y@k) }; '+AT('k')
        if u=='前の根 '+t: us='let k = loan_read(d) { |t| let y = ref_from_ptr(read, r0, t); read(y@k) }; '
        return f'let Own {{ r, a, d, n }} = {o}; {us}{DE}deallocate(a, erase_slot<N>(e)); finalize_domain(d); n'
    ls=AT('n') if u=='番号 L' else AT('u8(9)') if u=='変種 L は来ない' else ''
    return H+f+f'''export(c) fn go(c: bool) -> u8 {{ match try_allocate_one<N>() {{ None => {{ u8(0) }}, Some(g) => {{ let OneBacking {{ allocation: a0, raw: w0 }} = g; let s0 = into_slot<N>(w0); let d0 = lifetime_domain();
 let r0 = loan_read(d0) {{ |t| initialize(s0, N {{ k: u8(1), next: {OP}::None }}, t) }}; let k = f(Own {{ r: r0, a: a0, d: d0, n: u8(0) }}, u8({v}), {"c" if c=="c" else "true"});
 match k {{ Less(n) => {{ {ls}n }}, Here(o8) => {{ {arm('H','o8')} }}, More(o9) => {{ {arm('M','o9')} }}, }} }}, }} }}
fn main() -> unit {{ unit }}
'''
def bad(x):
    s,a,b,u,v,c=x
    for t,n,q in ([a,b] if c=='c' else [a]):
        big=n=='9' or n=='v' and v==9
        if u=='番号 '+t and big or u=='中身 '+t and q=='new9' or u=='前の根 '+t and q!='old' or u=='変種 L は来ない' and t=='L': return True
    return False
def run(K,i): return subprocess.run([K,'--check','/dev/stdin'],input=text(L[i]),capture_output=True,text=True).returncode
if __name__=='__main__':
    if sys.argv[1]=='show': x=L[int(sys.argv[2])]; print(text(x)); print(x,'悪' if bad(x) else '良',file=sys.stderr); sys.exit()
    n=1
    if sys.argv[1][:2]=='-n': n=int(sys.argv.pop(1)[2:])
    I=range(0,len(L),n); R=[]
    for K in sys.argv[1:]:
        with ThreadPoolExecutor(4) as p: R.append(list(p.map(lambda i:run(K,i),I)))
    nb=sum(bad(L[i]) for i in I); print(f'全{len(L)}本のうち{len(I)}本（悪{nb}）')
    for K,r in zip(sys.argv[1:],R):
        W1=[i for i,q in zip(I,r) if q==0 and bad(L[i])]; G=sum(q==0 and not bad(L[i]) for i,q in zip(I,r)); lo=[i for i,q,z in zip(I,r,R[0]) if q and z==0 and not bad(L[i])]
        print(K[-20:],'!!! 誤受理',len(W1),W1[:5],'良の受理',G,'/',len(I)-nb,'失う良',len(lo),lo[:5],'新しい良',sum(q==0 and z!=0 and not bad(L[i]) for i,q,z in zip(I,r,R[0])))
