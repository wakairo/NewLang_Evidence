"""PR 2669 の直した版（52057ae8）への反例：部品を仮引数で受けて組む定義、1つの腕で変えた中身、腕の中だけの事実。python3 parts69.py newlangc…"""
import sys,collections
from concurrent.futures import ThreadPoolExecutor
import run
from chosen import OWN,COMMON
from told33 import idx,two
from lift33 import WR,OP,BK
L=[]; SL='Cabinet::Sealed(Claim { root: %s, room: %s, rule: %s })'; CM='Claim { root: %s, room: %s, rule: %s }'
def o(n,ok,body,more='',w=two): L.append((n,ok,OWN+COMMON+more+f'export(c) fn go(c: bool, d: bool) -> u8 {{ {w(body)} }}\nfn main() -> unit {{ unit }}\n'))
T='let Claim { root: ar, room: ao, rule: ad } = a; let Claim { root: br, room: bo, rule: bd } = b; '
PS='r: ptr<Letter>, m: Allocation, l: LifetimeDomain, p: bool'; A=CM%('r','m','l'); SA=SL%('r','m','l')
MK={'選んで返す':f'fn mk({PS}) -> Cabinet {{ if (p) {{ {SA} }} else {{ let x = shut({A}); Cabinet::Vacant }} }}',
'そのまま返す':f'fn mk({PS}) -> Cabinet {{ {SA} }}','組んで返す':f'fn mk0({PS}) -> Claim {{ {A} }}\nfn mk({PS}) -> Cabinet {{ Cabinet::Sealed(mk0(r, m, l, p)) }}',
'早い return':f'fn mk({PS}) -> Cabinet {{ if (p) {{ return {SA}; }} else {{ unit }}; let x = shut({A}); Cabinet::Vacant }}',
'両方で渡す':f'fn mk({PS}) -> Cabinet {{ if (p) {{ {SA} }} else {{ let Claim {{ root, room, rule }} = {A}; {SL%("root","room","rule")} }} }}',
'変えて返す':f'fn mk({PS}) -> Cabinet {{ if (p) {{ let z = {A}; {OP("z")}{WR(1)}Cabinet::Sealed({BK}) }} else {{ let x = shut({A}); Cabinet::Vacant }} }}',
'終える関数へ':f'fn mk({PS}) -> Cabinet {{ let x = shut({A}); Cabinet::Vacant }}',
'選んだ後に match':f'fn mk({PS}) -> Cabinet {{ let k = if (p) {{ {SA} }} else {{ let x = shut({A}); Cabinet::Vacant }}; match k {{ Vacant => {{ Cabinet::Vacant }}, Sealed(z) => {{ Cabinet::Sealed(z) }}, }} }}'}
OR=dict(正しい=('良','ao','ad','bo','bd'),確保が逆=('悪','bo','ad','ao','bd'),Domainが逆=('悪','ao','bd','bo','ad'),両方が逆=('悪','bo','bd','ao','ad'))
for n,f in MK.items():
    for w,(ok,m1,d1,m2,d2) in OR.items():
        for cn in ('c','true','false'):
            o(f'{n} {w} {cn}',ok,T+f'let k = mk(ar, {m1}, {d1}, {cn}); let j = mk(br, {m2}, {d2}, {cn}); let o = close(k); let o2 = close(j); '+idx('o'),f+'\n')
            if ok=='悪' and cn!='c':continue
            o(f'{n} {w} {cn} 逆に終える',ok,T+f'let k = mk(ar, {m1}, {d1}, {cn}); let j = mk(br, {m2}, {d2}, d); let o = close(j); let o2 = close(k); '+idx('o'),f+'\n')
# 2人分の部品を受ける定義の中で入れ違える
P2='r: ptr<Letter>, m: Allocation, l: LifetimeDomain, s: ptr<Letter>, n: Allocation, k: LifetimeDomain, p: bool'
CALLS={'正しい':'ao, ad, br, bo','確保が逆':'bo, ad, br, ao'}
for n,x,y in (('定義は正しい','m','n'),('定義が逆','n','m')):
    f=f'fn mk({P2}) -> Cabinet {{ if (p) {{ let q = shut({CM%("s",y,"k")}); {SL%("r",x,"l")} }} else {{ let q = shut({CM%("r",x,"l")}); {SL%("s",y,"k")} }} }}\n'
    g=f'fn mk({P2}) -> Cabinet {{ if (p) {{ let q = shut({CM%("s","n","k")}); {SL%("r","m","l")} }} else {{ let q = shut({CM%("r","n","l")}); {SL%("s","m","k")} }} }}\n'
    for cn,ca in CALLS.items():
        good=(n=='定義は正しい')==(cn=='正しい')
        o(f'2人分 {n} 呼ぶ側 {cn}','良' if good else '悪',T+f'let k = mk(ar, {ca}, bd, c); let o = close(k); '+idx('o'),f)
        if n=='定義が逆': o(f'2人分 腕ごとに違う {cn}','悪',T+f'let k = mk(ar, {ca}, bd, c); let o = close(k); '+idx('o'),g)
# 2つの Claim を受けて部品を入れ違える
for n,ok,x,y in (('正しい','良','ao','bo'),('逆','悪','bo','ao')):
    o(f'Claim 2つ {n}',ok,'let k = mk(a, b, c); let o = close(k); '+idx('o'),'fn mk(a: Claim, b: Claim, p: bool) -> Cabinet { '+T+f'if (p) {{ let q = shut({CM%("br",y,"bd")}); {SL%("ar",x,"ad")} }} else {{ let q = shut({CM%("ar",x,"ad")}); {SL%("br",y,"bd")} }} }}\n')
# 1つの腕で変えた中身
E='let q9 = shut(b); '; CL='let o = close(k); '
def ch(n,ok,arm,other='let q1 = shut(a); Cabinet::Vacant',pre='',post=CL+idx('o')): o(f'中身 {n}',ok,E+pre+'let k = if (c) { '+arm+' } else { '+other+' }; '+post)
W=lambda v,x='a':OP(x)+f'loan_read(rule) {{ |s| let w = ref_from_ptr(write, root, s); store(w@seal, {v}) }}; '; S='Cabinet::Sealed('+BK+')'
ch('定数','良',W('u8(1)')+S); ch('定数 範囲外','悪',W('u8(200)')+S)
ch('外の数','良',W('y')+S,pre='let y = u8(1); '); ch('外の数 もう片方で変わる','良',W('y')+S,'loan_write(y) { |w| store(w, u8(200)) }; let q1 = shut(a); Cabinet::Vacant','let y = u8(1); ')
ch('外の数 もう片方で変わり、それを使う','悪',W('y')+S,'loan_write(y) { |w| store(w, u8(200)) }; let q1 = shut(a); Cabinet::Vacant','let y = u8(1); ',CL+'let v = loan_read(y) { |r| read(r) }; '+idx('v'))
ch('外の数 書いた後に変わる','悪',W('y')+'loan_write(y) { |w| store(w, u8(200)) }; '+S,pre='let y = u8(1); ',post='let v = loan_read(y) { |r| read(r) }; '+CL+idx('v'))
ch('条件つきで書く 範囲外','悪',OP('a')+'if (d) { '+WR(200)+'} else { '+WR(1)+'}; '+S); ch('条件つきで書く','良',OP('a')+'if (d) { '+WR(3)+'} else { '+WR(1)+'}; '+S)
ch('中の選択','良','if (d) { '+W('u8(1)')+S+' } else { let q1 = shut(a); Cabinet::Vacant }'); ch('中の選択 範囲外','悪','if (d) { '+W('u8(200)')+S+' } else { let q1 = shut(a); Cabinet::Vacant }'); ch('中の選択 片方はそのまま 範囲外','悪','if (d) { '+W('u8(200)')+S+' } else { Cabinet::Sealed(a) }'); ch('中の選択 片方はそのまま','良','if (d) { '+W('u8(1)')+S+' } else { Cabinet::Sealed(a) }')
ch('両方で渡し片方で変える','悪',W('u8(200)')+S,'Cabinet::Sealed(a)'); ch('両方で変える','良',W('u8(1)')+S,W('u8(3)')+S); ch('両方で変える 片方範囲外','悪',W('u8(1)')+S,W('u8(200)')+S)
SP='let Claim { root: ar, room: ao, rule: ad } = a; let h = ar; let a1 = Claim { root: ar, room: ao, rule: ad }; '
def cp(n,ok,arm,use,oth='let q1 = shut(a1); Cabinet::Vacant'): o(f'写し {n}',ok,E+SP+'let k = if (c) { '+arm+' } else { '+oth+' }; '+use)
RH='loan_read(%s) { |s| let r = ref_from_ptr(read, h, s); read(r@seal) }'
cp('変えた後に読む','悪',W('u8(200)','a1')+S,'let v = match k { Vacant => { u8(0) }, Sealed(z) => { '+OP('z')+'let x = '+RH%'rule'+'; let y = shut('+BK+'); x }, }; '+idx('v')); cp('変えた後に読む 範囲の中','良',W('u8(1)','a1')+S,'let v = match k { Vacant => { u8(0) }, Sealed(z) => { '+OP('z')+'let x = '+RH%'rule'+'; let y = shut('+BK+'); x }, }; '+idx('v'))
cp('空の道で読む','悪',W('u8(1)','a1')+S,'let v = match k { Vacant => { let t = lifetime_domain(); let x = '+RH%'t'+'; finalize_domain(t); x }, Sealed(z) => { shut(z) }, }; '+idx('v')); cp('終えた後に読む','悪',W('u8(1)','a1')+S,CL+'let t = lifetime_domain(); let x = '+RH%'t'+'; finalize_domain(t); '+idx('x'))
# 作り直し、Domain の取替えの後の写し
NEW='let e = loan_exclusive_read(rule) { |w| destroy(root, w) }; %slet n = loan_read(%s) { |s| initialize(e, Letter { seal: u8(%s) }, s) }; '
ND='let raw = erase_slot<Letter>(e); finalize_domain(rule); let f = lifetime_domain(); let e2 = into_slot<Letter>(raw); let n = loan_read(f) { |s| initialize(e2, Letter { seal: u8(%s) }, s) }; '; DE='let e = loan_exclusive_read(rule) { |w| destroy(root, w) }; '
for v,ok in ((1,'良'),(200,'悪')):
    cp(f'枠の取り直し {v}',ok,OP('a1')+NEW%('','rule',v)+SL%('n','room','rule'),CL+idx('o')); cp(f'Domain の取替え {v}',ok,OP('a1')+DE+ND%v+SL%('n','room','f'),CL+idx('o'))
RD2='let v = match k { Vacant => { u8(0) }, Sealed(z) => { '+OP('z')+'let x = '+RH%'rule'+'; let y = shut('+BK+'); x }, }; '+idx('v')
cp('枠の取り直しの後に古い写しを読む','悪',OP('a1')+NEW%('','rule',1)+SL%('n','room','rule'),RD2); cp('Domain の取替えの後に古い写しを読む','悪',OP('a1')+DE+ND%1+SL%('n','room','f'),RD2); cp('Domain の取替え 古い Domain も終える','悪',OP('a1')+DE+ND%1+SL%('n','room','f'),'finalize_domain(ad); '+CL+idx('o'))
cp('枠の取り直し 確保を終え忘れ','悪',OP('a1')+NEW%('','rule',1)+'Cabinet::Vacant',CL+idx('o')); cp('Domain の取替え 新しい方を終え忘れ','悪',OP('a1')+DE+ND%1+'let e9 = loan_exclusive_read(f) { |w| destroy(n, w) }; let r9 = erase_slot<Letter>(e9); deallocate(room, r9); Cabinet::Vacant',CL+idx('o'))
# 腕の中だけの事実が match の後に残らないか
KA='let k = if (c) { Cabinet::Sealed(a) } else { let q1 = shut(a); Cabinet::Vacant }; '
def fa(n,ok,sealed,vac='Cabinet::Vacant',pre='let x = other({ if (d) { u8(200) } else { u8(1) } }); ',post='let o1 = close(m); '+idx('x')):
    for t,sl in (('そのまま','Cabinet::Sealed(z)'),('変えて',OP('z')+WR(1)+S)):
        o(f'事実 {n} {t}',ok,E+KA+pre+'let m = match k { Vacant => { '+vac+' }, Sealed(z) => { '+sealed+sl+' }, }; '+post)
        o(f'事実 {n} {t} 関数の中',ok,E+KA+'let o = mk(k, d); '+idx('o'),f'fn mk(k: Cabinet, d: bool) -> u8 {{ {pre} let m = match k {{ Vacant => {{ {vac} }}, Sealed(z) => {{ {sealed}{sl} }}, }}; {post} }}\n')
fa('持つ腕の assert','悪','assert(x < u8(4)); '); fa('空の腕の assert','悪','','assert(x < u8(4)); Cabinet::Vacant'); fa('両方の assert（動かすと止まるのが正しい）','良','assert(x < u8(4)); ','assert(x < u8(4)); Cabinet::Vacant'); fa('持つ腕の if','悪','if (x < u8(4)) { unit } else { return shut(z); }; '); fa('空の腕の return','悪','','if (x < u8(4)) { unit } else { return u8(0); }; Cabinet::Vacant')
SX='let x = if (d) { Option<u8>::Some(u8(1)) } else { Option<u8>::None }; '
fa('持つ腕で書く外の数 範囲外','悪','loan_write(x) { |w| store(w, u8(200)) }; ',pre='let x = u8(1); ',post='let o1 = close(m); let v = loan_read(x) { |r| read(r) }; '+idx('v')); fa('空の腕で書く外の数 範囲外','悪','','loan_write(x) { |w| store(w, u8(200)) }; Cabinet::Vacant',pre='let x = u8(1); ',post='let o1 = close(m); let v = loan_read(x) { |r| read(r) }; '+idx('v'))
fa('空の腕は来ないと言い張る','悪','',post='let o1 = match m { Vacant => { '+idx('u8(200)')+' }, Sealed(y) => { shut(y) }, }; u8(0)')
if __name__=='__main__':
    V='-v' in sys.argv
    for k in [a for a in sys.argv[1:] if a[0]!='-']:
        with ThreadPoolExecutor(4) as p: R=list(p.map(lambda g: run.run(k,g[2]),L))
        c=collections.Counter(); dg=collections.defaultdict(list); print('##',k,len(L))
        for (n,ok,t),(q,lb,g,r) in zip(L,R):
            c[ok+('受理' if q==0 else '断る')]+=1; f=''
            if ok=='悪' and (q==0 or lb==0): f='!!! 誤受理 '+r[:150]
            elif r and r!='動いた': f='!!! '+r
            elif (q==0)!=(lb==0): f='食い違い'
            elif q not in(0,3) or 'INTERNAL' in g: f=f'異常 {q}'
            if f or V: print(f,ok,n,q,lb,g)
            if q: dg[ok+' '+g].append(n)
        print(dict(c))
        for a,b in sorted(dg.items()): print('  ',a,len(b),b[:3])
