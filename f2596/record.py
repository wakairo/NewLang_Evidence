"""要約（#2596）：定義ごとに、「途中の効果」に必ず入っているべき物。段Aの試作を見る前に固定した。
python3 record.py newlangc           全部の定義が今のmainを通ることを確かめる
python3 record.py --dump フォルダ    プログラムと expected.tsv（名前、必ず入る効果、入っていてはいけない効果）を書き出す
値が元に戻る形は、入口と出口の比較では見えない。ここは要約の中身を直接この表と比べる。関数は h、場所は仮引数の名前から書く
広い書き方（欄の代わりに全体、Unknown）は足りている。狭い物と、無い物が漏れ"""
import sys,os
from effects import D,E,MODES,callee,run,SW
EFF={ # effects.py の「有」の本体に、必ず入る効果
'ref の先':'Change(a)','読むだけに見える置換え':'Change(a)','欄':'Change(a.i)','全体で欄':'Change(a)','奥の欄':'Change(a.p.j)','配列の要素':'Change(a)','配列全体を渡して1つ':'Change(a[2])','分からない添字':'Change(a[*])','範囲の要素':'Change(a[*])','範囲へ写す':'Change(a[*])','入れ替え':'Change(a) Change(b)','直和の枝':'Change(a) Reset(a)','直和の中身':'Change(a.A)','呼ぶ側の関係':'Change(a)','ptr の先':'Change(*p.payload)','中身を調べない外の関数':'Change(a)','持ち主を含む構造体の数の欄':'Change(a.used)','持ち主の要素':'Change(a.data[*])','直和を替える、中身のref':'Reset(a)','直和を替えて戻す、中身のref':'Reset(a)','呼ぶ側の範囲':'入替え(a.data)','長さ':'入替え(a.data)','奥の持ち主':'入替え(a.t.data)'}
NOT={'欄':'Change(a.j)','奥の欄':'Change(a.p.i) Change(a.k)','持ち主を含む構造体の数の欄':'入替え(a.data)','直和の中身':'Reset(a)','持ち主の要素':'入替え(a.data)'}  # 入っていても安全。広過ぎるので数だけ見る
BACK=[ # 値は元に戻る。前後の比較では「変わらない」に見える
('同じ値を書く','a: ref<write,usize>','let o = read(a); store(a, o);','Change(a)'),
('0を書いて戻す','a: ref<write,usize>','let o = replace(a, usize(0)); store(a, o);','Change(a)'),
('2回入れ替える','a: ref<write,usize>, b: ref<write,usize>','swap(a, b); swap(a, b);','Change(a) Change(b)'),
('欄を戻す','a: ref<write,P>','let o = read(a@j); store(a@j, usize(0)); store(a@j, o);','Change(a.j)'),
('要素を戻す','a: span<write,usize>','if (n < len(a)) { let e = element(a, n); let o = read(e); store(e, usize(0)); store(e, o); } else { unit };','Change(a[*])'),
('中身を戻す','a: ref<write,V>','match a { A(k) => { let o = read(k); store(k, usize(0)); store(k, o); unit }, B => { unit }, };','Change(a.A)'),
('同じ枝で作り直す','a: ref<write,V>','let o = read(a); store(a, o);','Change(a) Reset(a)'),
('配列を替えて戻す','a: ref<write,T>','match try_heap_array<usize>(usize(4)) { None => { unit }, Some(hb) => { let o = replace(a@data, hb); let u = replace(a@data, o); release_heap(u); unit }, };','入替え(a.data)'),
]
def cases():
    for k,n,p,a,e,z,c in E:
        for m in MODES[:-1]: yield f'{n}/{m}',D+callee(p,e,m)+'fn main() -> unit { unit }\n',EFF[n],NOT.get(n,'')
    for n,p,e,x in BACK:
        for m in MODES[:-1]: yield f'{n}/{m}',D+callee(p,e,m)+'fn main() -> unit { unit }\n',x,''
J=list(cases())
if sys.argv[1]=='--dump':
    os.makedirs(sys.argv[2],exist_ok=True); L=[]
    for i,(n,t,x,y) in enumerate(J): open(f'{sys.argv[2]}/{i:03}.nl','w').write(t); L.append(f'{i:03}\t{n}\t{x}\t{y}\n')
    open(sys.argv[2]+'/expected.tsv','w').writelines(L)
else:
    bad=[(n,r) for n,t,_,_ in J if (r:=run(sys.argv[1],t))!='受理']; print(len(J),'個の定義、断る物',len(bad),bad[:12])
