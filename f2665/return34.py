#!/usr/bin/env python3
"""外側のDomainの持ち主 { ptr, Allocation } を、2つの出口で返す関数。辺の書き方の全部の組と、出口の形、呼び方。
返った中身は、出口ごとの正しい値と assert で比べる（違えば実行が止まる）。
usage: return34.py [-v] NEWLANGC...  悪は断り、良は通ってほしい。通った物は ASan で動かす"""
import sys,itertools,collections; sys.path.insert(0,__file__.rsplit('/',1)[0]); V='-v' in sys.argv; K=[a for a in sys.argv[1:] if a!='-v']; sys.argv=['x']; import run
from concurrent.futures import ThreadPoolExecutor
H='''struct Letter { seal: u8 }
struct Box { root: ptr<Letter>, room: Allocation }
'''
IDX='let t = Array<u8,4> { u8(1), u8(2), u8(3), u8(0) }; let gg = loan_read(t) { |z| read(element(array_span(z), usize(v))) }; '
# 置き場2つ g、h から1つを作る。印、本文、式
def make(k,o,dom='x',val='u8(1)',drop=True,room=None):
    return f'let OneBacking {{ allocation: m{k}, raw: w{k} }} = {k}; let OneBacking {{ allocation: m{o}, raw: w{o} }} = {o}; '+(f'deallocate(m{o}, w{o}); ' if drop else '')+f'let i = into_slot<Letter>(w{k}); let q = initialize(i, Letter {{ seal: {val} }}, {dom}); ',f'Box {{ root: q, room: m{room or k} }}'
TWO={'g':('良',*make('g','h')),'h':('良',*make('h','g')),'h 中身2':('良',*make('h','g',val='u8(2)')),'g 中身200':('中身',*make('g','h',val='u8(200)')),
 'g 別のDomain':('別',*make('g','h','y')),'h 別のDomain':('別',*make('h','g','y')),'g 相手を忘れる':('悪',*make('g','h',drop=False)),'g 相手の確保':('悪',*make('g','h',drop=False,room='h')),
 'g 相手を返してから':('悪',*(lambda a:(a[0]+'deallocate(mg, wh); ',a[1]))(make('g','h',drop=False,room='h')))}
# 受け取った a を返す。置き場 g は終える
D='let OneBacking { allocation: mg, raw: wg } = g; deallocate(mg, wg); '; O='let Box { root: p, room: m } = a; '; B='Box { root: p, room: m }'
ONE={'そのまま':('良',D,'a'),'組み直す':('良',D+O,B),'書く':('良',D+O+'let w = ref_from_ptr(write, p, x); store(w@seal, u8(2)); ',B),'200を書く':('中身',D+O+'let w = ref_from_ptr(write, p, x); store(w@seal, u8(200)); ',B),
 '別のDomainで書く':('別',D+O+'let w = ref_from_ptr(write, p, y); store(w@seal, u8(2)); ',B),'gを忘れる':('悪','','a'),'gの確保で組む':('悪','let OneBacking { allocation: mg, raw: wg } = g; '+O+'deallocate(m, wg); ','Box { root: p, room: mg }'),
 'gの根で組む':('悪','let OneBacking { allocation: mg, raw: wg } = g; '+O+'let i = into_slot<Letter>(wg); let q = initialize(i, Letter { seal: u8(1) }, x); deallocate(mg, wg); ','Box { root: q, room: m }'),
 '置き場に作り、aを忘れる':('悪','let OneBacking { allocation: mg, raw: wg } = g; let i = into_slot<Letter>(wg); let q = initialize(i, Letter { seal: u8(1) }, x); ','Box { root: q, room: mg }')}
def shapes(e1,e2):
    (_,x,a),(_,y,b)=e1,e2
    return {'早いreturn':f'if (c) {{ {x}return {a}; }} else {{ unit }}; {y}{b}','両方return':f'if (c) {{ {x}return {a}; }} else {{ {y}return {b}; }}',
     '2段':f'if (c) {{ if (d) {{ {x}return {a}; }} else {{ unit }}; {y}return {b}; }} else {{ unit }}; {x}{a}',
     'くり返しの中':f'loop (n = u8(0)) {{ if (c) {{ {x}return {a}; }} else {{ unit }}; if (n >= u8(2)) {{ {y}return {b}; }} else {{ unit }}; continue(n + u8(1)); }}',
     'くり返しの後':f'let n = loop (n = u8(0)) {{ if (c) {{ {x}return {a}; }} else {{ unit }}; if (n >= u8(2)) {{ break n; }} else {{ unit }}; continue(n + u8(1)); }}; {y}{b}',
     'match':f'match if (c) {{ Option<u8>::None }} else {{ Option<u8>::Some(u8(1)) }} {{ None => {{ {x}return {a}; }}, Some(n) => {{ {y}{b} }}, }}'}
T=[]
def got(u,v=True,check=''): return f'let Box {{ root: p, room: n }} = k; let v = loan_read({u}) {{ |x| let r = ref_from_ptr(read, p, x); read(r@seal) }}; '+check+(IDX if v else '')+f'let e = loan_exclusive_read({u}) {{ |x| destroy(p, x) }}; deallocate(n, erase_slot<Letter>(e)); finalize_domain(u1); finalize_domain(u2); u8(1)'
FREE=lambda k:f'let OneBacking {{ allocation: m{k}, raw: w{k} }} = {k}; deallocate(m{k}, w{k}); '
def go(a,rest): # a: a という持ち主を作るか
    s='let u1 = lifetime_domain(); let u2 = lifetime_domain(); '; F='finalize_domain(u1); finalize_domain(u2); u8(0)'
    return 'export(c) fn go(c: bool, d: bool) -> u8 { '+s+f'match try_allocate_one<Letter>() {{ None => {{ {F} }}, Some(g) => {{ match try_allocate_one<Letter>() {{ None => {{ {FREE("g")}{F} }}, Some(h) => {{ '+('let OneBacking { allocation: m, raw: w } = h; let i = into_slot<Letter>(w); let q = loan_read(u1) { |s| initialize(i, Letter { seal: u8(3) }, s) }; let a = Box { root: q, room: m }; ' if a else '')+rest+' }, } }, } }\nfn main() -> unit { unit }\n'
CALL={'違うDomain':('u1','u2'),'同じDomain':('u1','u1'),'逆のDomain':('u2','u1')}
for sig,edges,one in(('g: OneBacking, h: OneBacking',TWO,0),('a: Box, g: OneBacking',ONE,1)):
    for (n1,e1),(n2,e2) in itertools.product(edges.items(),edges.items()):
        for sn,body in shapes(e1,e2).items():
            fn=f'fn f({sig}, x: ref<read,LifetimeDomain>, y: ref<read,LifetimeDomain>, c: bool, d: bool) -> Box {{ {body} }}\n'
            for cn,(ux,uy) in CALL.items():
                if sn not in('早いreturn','くり返しの後') and cn=='逆のDomain': continue
                m={e1[0],e2[0]}; idx='中身' not in m
                # 呼ぶ側は u1 で治まると思って使う。辺が使う Domain が、全部 u1 でなければ悪い
                used={uy if e[0]=='別' else ux for n,e in((n1,e1),(n2,e2)) if not(one and n in('そのまま','組み直す'))}
                bad='悪' in m or bool(used-{'u1'})
                val=lambda n:200 if '200' in n else 2 if '中身2' in n or '書く' in n else 3 if one else 1
                want='wc' if sn=='2段' else '!c'
                for iv in((True,) if idx else (True,False)):
                    ok='悪' if bad or not idx and iv else '良'; inner=f'f({"a, g" if one else "g, h"}, x, {"x" if uy==ux else "y"}, c, d)'
                    call=f'loan_read({ux}) {{ |x| '+(inner if uy==ux else f'loan_read({uy}) {{ |y| {inner} }}')+' }'
                    T.append((ok,f'{"a" if one else "gh"} {n1} / {n2} {sn} {cn} {"番号に使う" if iv else ""}',H+fn+go(one,f'let k = {call}; '+got('u1',iv,('let wc = if (c) { if (d) { false } else { true } } else { false }; ' if sn=='2段' else '')+f'let wv = if ({want}) {{ u8({val(n2)}) }} else {{ u8({val(n1)}) }}; assert(v == wv); '))))
if __name__=='__main__':
    for k in K:
        c=collections.Counter(); dg=collections.Counter()
        with ThreadPoolExecutor(4) as p:
            for (ok,n,t),(q,l,g,r) in zip(T,p.map(lambda x:run.run(k,x[2]),T)):
                c[ok+('受理' if q==0 else '断る')]+=1; dg[ok+' '+g]+=q!=0
                if (ok=='悪' and q==0) or (q==0)!=(l==0) or r not in('','動いた') or 'INTERNAL' in g or q not in(0,3): print('!!!',ok,n,q,l,g,r[:200])
                elif V and ok=='良' and q: print('良断る',n,g)
        print(k,len(T),dict(c),dg.most_common(12))
