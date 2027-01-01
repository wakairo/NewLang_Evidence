"""gov.py の続き：再帰、直和とほかの引数、詰め直し。usage: gov2.py NEWLANGC…"""
import sys,collections
from concurrent.futures import ThreadPoolExecutor
from gov import H,RD,WR,run
G={}
IDX=lambda o: f'let t = Array<u8,4> {{ u8(1), u8(2), u8(3), u8(4) }}; loan_read(t) {{ |q| read(element(array_span(q), usize({o}))) }}'
def go(body,more,va=1,vb=2): return H+more+f'export(c) fn go(c: bool, d: bool) -> u8 {{ match mk(u8({va})) {{ Vacant => {{ u8(0) }}, Full(a) => {{ match mk(u8({vb})) {{ Vacant => {{ end(a) }}, Full(b) => {{ {body} }}, }} }}, }} }}\nfn main() -> unit {{ unit }}\n'
SP='let K { root: ra, room: oa, rule: da } = a; let K { root: rb, room: ob, rule: db } = b; '
BK='let x1 = end(K { root: ra, room: oa, rule: da }); let x2 = end(K { root: rb, room: ob, rule: db }); '
# 1 再帰。学んだ組は、再帰の呼出しと外からの呼出しの両方で要る
REC=lambda inner,d='d': f'fn rec(p: ptr<L>, s: ref<read,LifetimeDomain>, n: u8) -> u8 {{ if (n == u8(0)) {{ u8(0) }} else {{ let v = {inner}; rec(p, s, n - u8(1)) }} }}\n'
USE='{ let r = ref_from_ptr(read, p, s); read(r@v) }'
G['再帰 正しく']=('良',go(SP+'let v = loan_read(da) { |s| rec(ra, s, u8(3)) }; '+BK+'v',REC(USE)))
G['再帰 逆のDomain']=('悪',go(SP+'let v = loan_read(db) { |s| rec(ra, s, u8(3)) }; '+BK+'v',REC(USE)))
TW=lambda a,b: f'fn rec(p: ptr<L>, q: ptr<L>, s: ref<read,LifetimeDomain>, t: ref<read,LifetimeDomain>, n: u8) -> u8 {{ if (n == u8(0)) {{ u8(0) }} else {{ let v = {{ let r = ref_from_ptr(read, p, s); read(r@v) }}; rec({a}, {b}, n - u8(1)) }} }}\n'
for nm,a,b,lab in (('そのまま','p, q','s, t','良'),('両方入替え','q, p','t, s','良'),('Domainだけ入替え','p, q','t, s','悪'),('ptrだけ入替え','q, p','s, t','悪')):
    G['再帰2人 '+nm]=(lab,go(SP+'let v = loan_read(da) { |s| loan_read(db) { |t| rec(ra, rb, s, t, u8(3)) } }; '+BK+'v',TW(a,b)))
# 値で運ぶ再帰：本体の片方だけで使う
VAL=lambda d,w: f'fn rec(p: ptr<L>, m: Allocation, d: LifetimeDomain, n: u8) -> u8 {{ if (n == u8(0)) {{ end(K {{ root: p, room: m, rule: d }}) }} else {{ {w}rec(p, m, d, n - u8(1)) }} }}\n'
for nm,w,args,lab in (('書いてから','let y = '+WR('p','d')+'; ','ra, oa, da','良'),('書いてから 逆','let y = '+WR('p','d')+'; ','ra, oa, db','悪'),('使わない','','ra, oa, da','良'),('使わない 逆','','ra, oa, db','悪'),('終えてから','finalize_domain(d); ','ra, oa, da','悪')):
    rest='end(K { root: rb, room: ob, rule: '+('db' if 'da' in args else 'da')+' })'
    G['再帰 値 '+nm]=(lab,go(SP+f'let v = rec({args}, u8(2)); let z = {rest}; v',VAL('d',w)))
# 2 直和とほかの引数
def S(par,args,body,lab,nm,va=1,vb=2,pre='',post=''): G['直和と '+nm]=(lab,go(pre+f'let v = f(B::Full(a), {args}); '+post,f'fn f(x: B, {par}) -> u8 {{ {body} }}\n',va,vb))
M=lambda v,f: f'match x {{ Vacant => {{ {v} }}, Full(k) => {{ {f} }}, }}'
S('y: K','b',M('end(y)','let o = end(k); end(y)'),'良','持ち主',post='v'); S('y: K','b',M('u8(0)','let o = end(k); end(y)'),'悪','持ち主 空の腕で忘れる',post='v'); S('y: K','b',M('end(y)','end(k)'),'悪','持ち主 忘れる',post='v')
S('y: K','b',M('end(y)','let o = end(k); let z = end(y); end(y)'),'悪','持ち主 2度',post='v')
S('y: K','b',M('end(y)','let K { root: p, room: m, rule: d } = k; let K { root: q, room: n, rule: e } = y; let v = '+RD('p','e')+'; let o = end(K { root: p, room: m, rule: d }); end(K { root: q, room: n, rule: e })'),'悪','持ち主 中で組を取り違える',post='v')
S('y: K','b',M('end(y)','let K { root: p, room: m, rule: d } = k; let K { root: q, room: n, rule: e } = y; let o = end(K { root: p, room: n, rule: d }); end(K { root: q, room: m, rule: e })'),'悪','持ち主 Allocationを取り違える',post='v')
S('y: B','B::Full(b)',M('match y { Vacant => { u8(0) }, Full(j) => { end(j) }, }','let o = end(k); match y { Vacant => { o }, Full(j) => { end(j) }, }'),'良','2つ目の直和',post='v')
S('y: B','B::Full(b)',M('match y { Vacant => { u8(0) }, Full(j) => { end(j) }, }','end(k)'),'悪','2つ目の直和を忘れる',post='v')
S('y: B','B::Full(b)',M('u8(0)','let o = end(k); match y { Vacant => { o }, Full(j) => { end(j) }, }'),'悪','2つ目の直和を空の腕で忘れる',post='v')
S('p: ptr<L>, e: ref<read,LifetimeDomain>','rb, s',M('u8(0)','let o = end(k); let r = ref_from_ptr(read, p, e); read(r@v)'),'良','ptr と Domain',pre='let K { root: rb, room: ob, rule: db } = b; let w = loan_read(db) { |s| '.replace('let v','')+' ',post='v }; let z = end(K { root: rb, room: ob, rule: db }); w')
# span、ref と、長さ・中身
ARR='let t = Array<u8,4> { u8(1), u8(2), u8(3), u8(4) }; '
for nm,g,lab in (('span 確かめて','if (usize(o) < len(s)) { read(element(s, usize(o))) } else { u8(0) }','良'),('span 確かめず','read(element(s, usize(o)))','悪'),('span 定数4','read(element(s, usize(4)))','悪')):
    G['直和と '+nm]=(lab,go(ARR+'let v = loan_read(t) { |q| f(B::Full(a), array_span(q)) }; let z = end(b); v',f'fn f(x: B, s: span<read,u8>) -> u8 {{ let o = {M("u8(1)","end(k)")}; {g} }}\n',200))
for nm,w,lab in (('ref へ 200 を書く','store(r, u8(200))','悪'),('ref へ 2 を書く','store(r, u8(2))','良'),('ref へ中身を書く','store(r, o)','悪')):
    G['直和と '+nm]=(lab,go('let i = u8(0); let v = loan_write(i) { |r| f(B::Full(a), r) }; let z = end(b); '+IDX('i'),f'fn f(x: B, r: ref<write,u8>) -> u8 {{ match x {{ Vacant => {{ u8(0) }}, Full(k) => {{ let o = end(k); {w}; o }}, }} }}\n',200))
# 3 詰め直し
RF=lambda v: 'let e = loan_exclusive_read(rule) { |z| destroy(root, z) }; let root2 = loan_read(rule) { |s| initialize(e, L { v: u8(%s), w: u8(0) }, s) }; '%v
OP='let K { root, room, rule } = k; '
N='K { root: root2, room: room, rule: rule }'; O='K { root: root, room: room, rule: rule }'
for nm,f,lab in (('両腕で片付ける',OP+f'if (c) {{ {RF(1)}end({N}) }} else {{ end({O}) }}','良'),('前の根で終える',OP+f'if (c) {{ {RF(1)}end({O}) }} else {{ end({O}) }}','悪'),('合流の後に前の根を読む',OP+f'let u = if (c) {{ {RF(1)}end({N}) }} else {{ end({O}) }}; '+'u8(0)','良'),('合流の後に読む',OP+f'let n = if (c) {{ {RF(1)}{N} }} else {{ {O} }}; let K {{ root: r1, room: o1, rule: d1 }} = n; let v = {RD("root","d1")}; let z = end(K {{ root: r1, room: o1, rule: d1 }}); v','悪'),('詰め直さず終える',OP+f'if (c) {{ let e = loan_exclusive_read(rule) {{ |z| destroy(root, z) }}; let b2 = erase_slot<L>(e); finalize_domain(rule); deallocate(room, b2); u8(1) }} else {{ end({O}) }}','良'),('詰めて終え忘れ',OP+f'if (c) {{ {RF(1)}u8(1) }} else {{ end({O}) }}','悪')):
    for w in ('中','外'):
        t=f'fn f(k: K, c: bool) -> u8 {{ {f} }}\n'; G[f'詰め直し {nm} {"関数" if w=="外" else "その場"}']=(lab,go('let v = f(a, c); let z = end(b); v',t) if w=='外' else go('let k = a; let v = { '+f+' }; let z = end(b); v',''))
for nm,x,y,lab in (('返す',1,2,'良'),('返す 範囲外',200,2,'悪')):
    for h in (0,1):
        f=OP+f'if (c) {{ {RF(x)}{N} }} else {{ {O} }}'
        G[f'詰め直して{nm} {h}']=(lab,go('let n = '+('f(a, c)' if h else '{ let k = a; '+f+' }')+'; let o = end(n); let z = end(b); '+IDX('o'),f'fn f(k: K, c: bool) -> K {{ {f} }}\n' if h else '',1))
if __name__=='__main__':
    V='-v' in sys.argv
    for k in [a for a in sys.argv[1:] if a!='-v']:
        with ThreadPoolExecutor(6) as p: R=list(p.map(lambda g: run.run(k,g[1]),G.values()))
        c=collections.Counter(); print('##',k)
        for (n,(lab,t)),(q,l,g,r) in zip(G.items(),R):
            c[lab+('受理' if q==0 else '断る')]+=1
            f='!!! 誤受理' if lab=='悪' and (q==0 or l==0) else '!!! '+r[:80] if r and r!='動いた' else '食い違い' if (q==0)!=(l==0) else '良を断る' if lab=='良' and q else ''
            if f or V: print(f,lab,n,q,l,g)
        print(dict(c))
