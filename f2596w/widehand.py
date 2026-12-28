"""広い探し方でだけ通る定義の、結果と効果に頼る呼ぶ側（#2596、第21回）。python3 widehand.py newlangc [x]
核：行を数えるくり返し。結果 r は 1 <= r <= n+1。広い探し方が要る。渡し方 × 呼ぶ側の使い方 × 置き方。悪い使い方を受理したら !!!
標準エラーに「told, wide passes=1」が出る版（試作）なら、その道を通った本数も数える"""
import sys,re,subprocess,tempfile,itertools,collections
from concurrent.futures import ThreadPoolExecutor
K=sys.argv[1]
T='struct P { i: usize, j: usize }\nsum V { A(usize), B, }\nfn hh(p: ref<read,usize>) -> usize { read(p) }\n'
CORE='loop (i = usize(0), line = usize(1)) { if (i >= len(s)) { break line; } else { unit }; if (read(element(s, i)) == u8(9)) { continue(i + usize(1), line + usize(1)); } else { continue(i + usize(1), line); } }'
S='s: span<read,u8>'
# hh を呼ぶので、f は要約で進む検査になる。bool をはさんだ条件（PR 2593）。普通の探し方では n+1 を示せない
WIDE='let wn = len(s); let wm = hh(w@j); let wa = wn < usize(5); let wb = wm < usize(3); let wc = if (wb) { wa } else { wb }; let wz = if (wc) { wn + usize(1) } else { usize(1) }; '
# 渡し方：（関数、呼んで r を得る文）。どれも w@i、w@j は 0 か 1 以上のまま
way={
'戻り値':(f'fn f({S}, w: ref<write,P>) -> usize {{ {CORE} }}','let r = f(s, w);'),
'戻り値 途中で戻る':(f'fn f({S}, w: ref<write,P>) -> usize {{ if (len(s) == usize(0)) {{ return usize(1); }} else {{ unit }}; {CORE} }}','let r = f(s, w);'),
'場所へ書く':(f'fn f({S}, w: ref<write,P>) -> unit {{ let r = {CORE}; store(w@i, r) }}','f(s, w); let r = read(w@i);'),
'書いて返す':(f'fn f({S}, w: ref<write,P>) -> usize {{ let r = {CORE}; store(w@i, r); r }}','let r = f(s, w);'),
'構造体':(f'fn f({S}, w: ref<write,P>) -> P {{ let r = {CORE}; P {{ i: r, j: len(s) }} }}','let q = f(s, w); let r = q@i;'),
'直和':(f'fn f({S}, w: ref<write,P>) -> V {{ let r = {CORE}; V::A(r) }}','let r = match f(s, w) { A(z) => { z }, B => { usize(1) }, };'),
'間に1つ':(f'fn e({S}, w: ref<write,P>) -> usize {{ {CORE} }}\nfn f({S}, w: ref<write,P>) -> usize {{ let r = e(s, w); store(w@i, r); r }}','let r = f(s, w);'),
'要素へ':(f'fn f({S}, w: ref<write,P>) -> usize {{ let r = {CORE}; if (r > usize(3)) {{ store(w@j, usize(0)); }} else {{ unit }}; r }}','let r = f(s, w);'),
}
G='if (len(s) < usize(1000)) { %s } else { usize(0) }'
use={ # 名前: (良か悪, r の後の式, r の前の文)
'良 上限':('良','len(s) + usize(1) - r',''),
'良 1以上':('良','usize(9) / r',''),
'悪 上限を1つ欲張る':('悪','len(s) - r',''),
'悪 1つ下で割る':('悪','{ let z = r - usize(1); usize(9) / z }',''),
'悪 下限と取り違える':('悪','r - len(s)',''),
'悪 短い別の物の長さ':('悪','{ let u = subspan(s, usize(0), len(s) / usize(2)); len(u) + usize(1) - r }',''),
'悪 要素の番号':('悪','{ let t = r; usize(read(element(s, t))) }',''),
}
old={ # 書かれる物の古い値に頼る：f が w@i を書く渡し方では悪い
'古い値':'let o = read(w@i); if (o == usize(7)) { %s let y = read(w@i); let z = y - usize(7); z } else { usize(0) }',
'古い値 j':'let o = read(w@j); if (o == usize(7)) { %s let y = read(w@j); let z = y - usize(7); z } else { usize(0) }'}
place={'そのまま':'%s','片方の腕':'if (c) { %s } else { usize(0) }','くり返し':'loop (k = usize(0), t = usize(0)) { if (k == usize(3)) { break t; } else { unit }; let t2 = { %s }; continue(k + usize(1), t2); }','2回':'let t1 = { %s }; let t2 = { %s }; if (c) { t1 } else { t2 }'}
way={a:(re.sub(r'(ref<write,P>\) -> \S+ \{ )(?!let r = e\()',lambda m:m[1]+WIDE,f),g) for a,(f,g) in way.items()}
# 結果そのものが、広い探し方の証明から出る
way['広い値を返す']=(f'fn f({S}, w: ref<write,P>) -> usize {{ {WIDE}wz }}','let r = f(s, w);')
way['広い値を書く']=(f'fn f({S}, w: ref<write,P>) -> unit {{ {WIDE}store(w@i, wz) }}','f(s, w); let r = read(w@i);')
E={}
for (a,(f,g)),(p,h) in itertools.product(way.items(),place.items()):
    C=lambda b:T+f+f'\nexport(c) fn go(nonnull s: span<read,u8>, x: usize, y: usize, c: bool) -> usize {{ let q0 = P {{ i: x, j: y }}; loan_write(q0) {{ |w| '+h.replace('%s',b)+' } }\n'
    for u,(k,e,_) in use.items(): E[f'{k} {a}/{u}/{p}']=C(G%(g+' '+e))
    for u,b in old.items():
        w={'古い値':'store(w@i' in f,'古い値 j':'store(w@j' in f}[u]
        E[f'{"悪" if w else "良"} {a}/{u}/{p}']=C(b%g)
def one(n):
    with tempfile.NamedTemporaryFile('w',suffix='.nl') as h:
        h.write(E[n]); h.flush(); q=subprocess.run([K,'--check',h.name],capture_output=True,text=True)
    m=re.search(r'error\(\w+\)\[([^\]]+)\]: (.*)',q.stderr); return n,q.returncode,m and m[0][:110],'told, wide passes=1' in q.stderr,'told result=0' in q.stderr
if __name__=='__main__':
    c=collections.Counter()
    with ThreadPoolExecutor(4) as x:
        for n,rc,m,w,t in x.map(one,E):
            c[n[0]+('受理' if rc==0 else '断る')+('、広い要約' if w else '')+('、統合の道' if t else '')]+=1
            if rc==0 and n[0]=='悪': print('!!! 誤受理',n)
            if len(sys.argv)>2 or (rc and n[0]=='良'): print(n,rc,m)
    print(len(E),dict(c))
