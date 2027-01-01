#!/usr/bin/env python3
"""構造体の持ち主 a と直和の持ち主 k を受け取り、構造体の方を返す関数。返す包みの部品の組合せを全部、呼び方も変えて試す。
usage: whole34.py NEWLANGC...   印は持たず、通った物を ASan で動かす"""
import sys,itertools,collections,re; sys.path.insert(0,__file__.rsplit('/',1)[0]); K=[a for a in sys.argv[1:] if a!='-v']; V='-v' in sys.argv; sys.argv=['x']; import wide69 as w, run
from concurrent.futures import ThreadPoolExecutor
HEAD=w.prog(1,False)[0].split('fn cut')[0].split('export(c)')[0]
T=[]
A='let Claim { root: ra, room: ma, rule: ua } = a; '
# 直和の側の終え方
END={'close':'let e = close(k); ','match':'match k { Vacant => { unit }, Sealed(b) => { let e = shut(b); unit }, }; ','残す':''}
def put(n,t): T.append((n,HEAD+t+'\nfn main() -> unit { unit }\n'))
def caller(call): return f'export(c) fn go(c: bool, d: bool) -> u8 {{ match open(u8(1)) {{ Vacant => {{ u8(0) }}, Sealed(a) => {{ match open(u8(2)) {{ Vacant => {{ shut(a) }}, Sealed(b) => {{ {call} }}, }} }}, }} }}'
CALLS={'組のまま':'let r = f(a, Cabinet::Sealed(b), c); let o = shut(r); u8(1)','空':'let o1 = shut(b); let r = f(a, Cabinet::Vacant, c); let o = shut(r); u8(1)',
 '選んだ直和':'let k = if (d) { let o1 = shut(b); Cabinet::Vacant } else { Cabinet::Sealed(b) }; let r = f(a, k, c); let o = shut(r); u8(1)',
 'Domainを入れ替えて':'let Claim { root: p, room: q, rule: s } = a; let Claim { root: p2, room: q2, rule: s2 } = b; let r = f(Claim { root: p, room: q, rule: s2 }, Cabinet::Sealed(Claim { root: p2, room: q2, rule: s }), c); let o = shut(r); u8(1)',
 '確保を入れ替えて':'let Claim { root: p, room: q, rule: s } = a; let Claim { root: p2, room: q2, rule: s2 } = b; let r = f(Claim { root: p, room: q2, rule: s }, Cabinet::Sealed(Claim { root: p2, room: q, rule: s2 }), c); let o = shut(r); u8(1)',
 '返った物を2度':'let r = f(a, Cabinet::Sealed(b), c); let o = shut(r); let o2 = shut(a); u8(1)','返った物を忘れる':'let r = f(a, Cabinet::Sealed(b), c); u8(1)',
 '前の根で読む':'let Claim { root: p, room: q, rule: s } = a; let r = f(Claim { root: p, room: q, rule: s }, Cabinet::Sealed(b), c); let Claim { root: p2, room: q2, rule: s2 } = r; let v = loan_read(s2) { |s| let w = ref_from_ptr(read, p, s); read(w@seal) }; let o = shut(Claim { root: p2, room: q2, rule: s2 }); u8(1)',
 '直和の根で読む':'let Claim { root: p, room: q, rule: s } = b; let r = f(a, Cabinet::Sealed(Claim { root: p, room: q, rule: s }), c); let Claim { root: p2, room: q2, rule: s2 } = r; let v = loan_read(s2) { |s| let w = ref_from_ptr(read, p, s); read(w@seal) }; let o = shut(Claim { root: p2, room: q2, rule: s2 }); u8(1)'}
M='match k { Vacant => { %s }, Sealed(b) => { let Claim { root: rb, room: mb, rule: ub } = b; %s }, }'
W=lambda r,m,u: f'Claim {{ root: {r}, room: {m}, rule: {u} }}'
F={}
for en,e in END.items(): F[f'そのまま {en}']=e+'a'; F[f'開いて組む {en}']=A+e+W('ra','ma','ua')
# 中を開き、部品をどれでも組む。残りは shut で終える
for r,m,u in itertools.product('ab',repeat=3):
    o={'a':'b','b':'a'}; rest=W('r'+o[r],'m'+o[m],'u'+o[u])
    F[f'腕で {r}{m}{u}']=A+M%(W('ra','ma','ua'),f'let y = {W("r"+r,"m"+m,"u"+u)}; let e = shut({rest}); y')
    F[f'直和を返す {r}{m}{u}']=None
for n,q in {'作り直して返す':'let x = loan_exclusive_read(ua) { |w| destroy(ra, w) }; let n = loan_read(ua) { |s| initialize(x, Letter { seal: u8(3) }, s) }; '+W('n','ma','ua'),
  '作り直して古い根で返す':'let x = loan_exclusive_read(ua) { |w| destroy(ra, w) }; let n = loan_read(ua) { |s| initialize(x, Letter { seal: u8(3) }, s) }; '+W('ra','ma','ua'),
  '壊して返す':'let x = loan_exclusive_read(ua) { |w| destroy(ra, w) }; '+W('ra','ma','ua'),
  'Domainを替えて返す':'let x = loan_exclusive_read(ua) { |w| destroy(ra, w) }; finalize_domain(ua); let z = lifetime_domain(); let n = loan_read(z) { |s| initialize(x, Letter { seal: u8(3) }, s) }; '+W('n','ma','z')}.items(): F[n]=A+END['close']+q
F['終えて返す']=END['close']+'let o = shut(a); a'
F['新しい物を返す']=END['close']+'match open(u8(3)) { Vacant => { a }, Sealed(z) => { let o = shut(a); z }, }'
F['早い return']='if (c) { '+END['close']+'return a; } else { unit }; match k { Vacant => { a }, Sealed(b) => { let o = shut(a); b }, }'
F['選ぶ']='match k { Vacant => { a }, Sealed(b) => { if (c) { let o = shut(a); b } else { let o = shut(b); a } }, }'
for (fn,f),(cn,c) in itertools.product(F.items(),CALLS.items()):
    if f: put(f'Claim {fn} ／ {cn}',f'fn f(a: Claim, k: Cabinet, c: bool) -> Claim {{ {f} }}\n'+caller(c))
# 結果が直和: 構造体の方を直和に入れて返す
U='match %s { Vacant => { u8(0) }, Sealed(r) => { shut(r) }, }; u8(1)'
G={'包む':END['close']+'Cabinet::Sealed(a)','包む・開いて':A+END['close']+'Cabinet::Sealed('+W('ra','ma','ua')+')','残す':'Cabinet::Sealed(a)','選ぶ':'match k { Vacant => { Cabinet::Sealed(a) }, Sealed(b) => { if (c) { let o = shut(a); Cabinet::Sealed(b) } else { let o = shut(b); Cabinet::Sealed(a) } }, }','空も':END['close']+'if (c) { Cabinet::Sealed(a) } else { let o = shut(a); Cabinet::Vacant }','早い':'if (c) { '+END['close']+'return Cabinet::Sealed(a); } else { unit }; let o = shut(a); k'}
for r,m,u in itertools.product('ab',repeat=3):
    o={'a':'b','b':'a'}; rest=W('r'+o[r],'m'+o[m],'u'+o[u]); y=W('r'+r,'m'+m,'u'+u)
    G[f'腕で {r}{m}{u}']=A+M%('Cabinet::Sealed('+W('ra','ma','ua')+')',f'let y = {y}; let e = shut({rest}); Cabinet::Sealed(y)')
    G[f'腕で 忘れる {r}{m}{u}']=A+M%('Cabinet::Sealed('+W('ra','ma','ua')+')',f'Cabinet::Sealed({y})')
for (fn,f),(cn,c) in itertools.product(G.items(),CALLS.items()):
    if '根で読む' in cn: continue
    c=re.sub(r'let r = (f\(.*?, c\)); let o = shut\(r\); ',r'let r = \1; let o = close(r); ',c)
    put(f'Cabinet {fn} ／ {cn}',f'fn f(a: Claim, k: Cabinet, c: bool) -> Cabinet {{ {f} }}\n'+caller(c))
# 構造体を2つと直和を1つ受け取り、2つの構造体の部品を混ぜて返す
C3='export(c) fn go(c: bool, d: bool) -> u8 { match open(u8(1)) { Vacant => { u8(0) }, Sealed(a) => { match open(u8(2)) { Vacant => { shut(a) }, Sealed(b) => { let k = open(u8(3)); %s } }, } }, } }'.replace('} }, } }, } }','}, } }, } }')
SW={'組のまま':('a','b',''),'Domainを入れ替えて':(W('p','q','s2'),W('p2','q2','s'),1),'確保を入れ替えて':(W('p','q2','s'),W('p2','q','s2'),1),'根を入れ替えて':(W('p2','q','s'),W('p','q2','s2'),1)}
for (r,m,u),left,(cn,(x,y,op)) in itertools.product(itertools.product('ab',repeat=3),('終える','忘れる','2つとも返す'),SW.items()):
    o={'a':'b','b':'a'}; one=W('r'+r,'m'+m,'u'+u); two=W('r'+o[r],'m'+o[m],'u'+o[u])
    f=A+'let Claim { root: rb, room: mb, rule: ub } = b; '+END['close']
    pre='let Claim { root: p, room: q, rule: s } = a; let Claim { root: p2, room: q2, rule: s2 } = b; ' if op else ''
    if left=='2つとも返す':
        put(f'2つ {r}{m}{u} {left} ／ {cn}','struct Pair { one: Cabinet, two: Cabinet }\nfn f(a: Claim, b: Claim, k: Cabinet) -> Pair { '+f+f'Pair {{ one: Cabinet::Sealed({one}), two: Cabinet::Sealed({two}) }} }}\n'+C3%(pre+f'let Pair {{ one: r, two: t }} = f({x}, {y}, k); let o = close(r); let o2 = close(t); u8(1)'))
    else: put(f'2つ {r}{m}{u} {left} ／ {cn}','fn f(a: Claim, b: Claim, k: Cabinet) -> Cabinet { '+f+(f'let e2 = shut({two}); ' if left=='終える' else '')+f'Cabinet::Sealed({one}) }}\n'+C3%(pre+f'let r = f({x}, {y}, k); let o = close(r); u8(1)'))
for k in K:
    c=collections.Counter()
    with ThreadPoolExecutor(4) as p: R=list(p.map(lambda x:run.run(k,x[1]),T))
    for (n,t),(q,l,g,r) in zip(T,R):
        c['受理' if q==0 else '断る '+g]+=1
        if r and r!='動いた' or (q==0)!=(l==0) or q not in(0,3) or 'INTERNAL' in g: print('!!!',n,q,l,g,r[:300])
        if V: print(n,q,g)
    print(k,len(T),c.most_common(20))
