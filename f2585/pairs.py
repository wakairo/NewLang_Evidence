"""答えの使い回し（#2567、2版目）：1つの関数を、1つ目は安全、2つ目は危ない引数で続けて呼ぶ組。使い回しを切った版と答えを比べる。
python3 pairs.py 切った版 使う版…   （XC=0 を付けた包みも渡す）"""
import subprocess,sys,itertools,collections
from concurrent.futures import ThreadPoolExecutor
P='struct R { a: usize, b: usize }\nsum K { One(usize), Two, }\n'
# 呼ばれる側（定義だけなら通る）: 名前 → (仮引数, 戻り値の型, 本体, 呼び方)
W,Rd='span<write,u8>','span<read,u8>'
BODY={
'写す':(f'd: {W}, s: {Rd}','unit','if (len(d) == len(s)) { copy_elements(d, s); unit } else { unit }','sp'),
'1つ書いて読む':(f'd: {W}, s: {Rd}','u8','if (usize(0) < len(d) && usize(0) < len(s)) { store(element(d, usize(0)), u8(9)); read(element(s, usize(0))) } else { u8(0) }','sp'),
'長さで守って読む':(f'd: {W}, s: {Rd}','u8','if (usize(1) < len(s)) { read(element(s, usize(1))) } else { u8(0) }','sp'),
'小さい方の長さ':(f'd: {W}, s: {Rd}','usize','if (len(d) < len(s)) { len(d) } else { len(s) }','len'),
'割って返す':(f'd: {W}, s: {Rd}','usize','let k = len(s); if (k == usize(0)) { usize(1) } else { k }','len'),
}
SP={'前':'subspan(x, usize(0), usize(2))','後':'subspan(x, usize(2), usize(2))','中':'subspan(x, usize(1), usize(2))','n前':'subspan(x, usize(0), n)','n後':'subspan(x, n, n)','k':'subspan(x, k, n)','全':'x','空':'subspan(x, usize(0), usize(0))','別':'y','別n':'subspan(y, usize(0), n)'}
def text(b,pairs,wrap,g,use,entry):
    par,ret,body,kind=BODY[b]; h=f'fn h({par}) -> {ret} {{ {body} }}\n'
    if wrap: h+=f'fn w({par}) -> {ret} {{ let r = h(d, s); r }}\n'
    c='w' if wrap else 'h'; t=''
    for i,(d,s) in enumerate(pairs): t+=f'let v{i} = {c}({SP[d]}, {SP[s]}); '+(f'let e{i} = read(element({SP[s]}, v{i} - usize(1))); ' if kind=='len' and use else '')
    f='fn f(x: span<write,u8>, y: span<read,u8>, n: usize, k: usize) -> usize { '+g+t+'usize(0) }\n'
    m='fn main() -> unit { unit }\n'
    if entry: m='export(c) fn go(nonnull x: span<write,u8>, nonnull y: span<read,u8>, n: usize, k: usize) -> usize { let r = f(x, y, n, k); r }\n'+m
    return P+h+f+m
G='if (usize(4) <= len(x) && usize(4) <= len(y)) { unit } else { return usize(0); }; if (n <= len(x) && n <= len(y)) { unit } else { return usize(0); }; if (n <= { len(x) - n }) { unit } else { return usize(0); }; if (k <= { len(x) - n }) { unit } else { return usize(0); }; '
def run(x,t):
    q=subprocess.run([x,'--check','/dev/stdin'],input=t,capture_output=True,text=True); return q.returncode,(q.stderr.split('[')[1].split(']')[0] if '[' in q.stderr else q.stderr[:80])
def cases():
    A=[(d,s) for d in('前','中','n前','n後','全','空') for s in SP if not s.startswith('別') or d in('前','n前','全')]
    for b in BODY:
        for p,q in itertools.product(A,A):
            if p!=q: yield (b,(p,q))
if __name__=='__main__':
    X=sys.argv[1:]; c=collections.Counter(); C=list(cases())
    import random; random.Random(7).shuffle(C)
    N=int(__import__('os').environ.get('N','2500')); J=[(b,pp,random.Random(i).choice([0,1]),G,random.Random(i+9).choice([0,0,1]),random.Random(i+5).choice([0,1])) for i,(b,pp) in enumerate(C[:N])]
    def one(j): t=text(*j); return j,t,[run(x,t) for x in X]
    with ThreadPoolExecutor(4) as ex:
        for j,t,r in ex.map(one,J):
            c['受理' if r[0][0]==0 else '断る '+r[0][1]]+=1
            for x,y in zip(X[1:],r[1:]):
                if y!=r[0]: c['違う '+x]+=1; (c['違う '+x]<6) and print('違う',x,j[0],j[1],j[2],j[4:],r[0],y)
    print(dict(c))
