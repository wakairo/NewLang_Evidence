"""cand35.py の続き（#2596 行8-2、第36回の先行）：再帰で置く、2段目より先の link、新しく確保した物を置く、2つの変数から選んだ ptr（P02）。
usage: cand36.py newlangc…      cand36.py show 番号      CAND_ARM=true|false で片方の腕だけにする"""
import cand35 as C
from cand35 import *
from chosen import OWN
B=C.L; C.L=L=[]
HD=lambda p,q,f='next':f'loan_read(d1) {{ |s| {W("w1",p,"s")}store(w1@{f}, {SM(q)}) }}; '
def raw(mark,shape,name,helpers,body,old=None,live='xyzv',dec='',vd='d1'):
    """cand35.add と同じ入れ物で、関数を自分で書く"""
    n=len(C.L); C.add(mark,shape,name,'いつも','読む',body,old=old,end=''.join(FIN(k,None,vd if k=='v' else 'd1') for k in live),vd=vd)
    m,sh,nm,t,_=C.L[n]; i=t.index('fn ln('); j=t.index('export(c)'); C.L[n]=(m,sh,name,t[:i]+dec+AP+helpers+t[j:],'')
DP=f'd: {D}'
# N 再帰で置く。深さ n まで自分を呼ぶ
REC={'底で置く':'if (n == u8(0)) { if (c) { store(w@next, SQ); unit } else { unit }; u8(0) } else { '+'rc(p, q, o, d, c, {n - u8(1)})'+' }',
 '行きで置く':'if (c) { store(w@next, SQ); unit } else { unit }; if (n == u8(0)) { u8(0) } else { rc(p, q, o, d, c, {n - u8(1)}) }',
 '入れ替えて呼ぶ':'store(w@next, SQ); if (n == u8(0)) { u8(0) } else { rc(p, o, q, d, c, {n - u8(1)}) }'}
for k,b in REC.items():
    f=f'fn rc(p: ptr<N>, q: ptr<N>, o: ptr<N>, {DP}, c: bool, n: u8) -> u8 {{ '+W('w','p')+b.replace('SQ',SM('q'))+' }\n'
    for us in('linkの先と引数','引数とlinkの先'):
        g=lambda q,o,b_:f'let n0 = loan_read(d1) {{ |s| rc(xr, {q}, {o}, s, c, u8(1)) }}; let o = loan_read(d1) {{ |s| us(xr, {b_}, s, c) }}; '
        raw('悪','N 再帰で置いた候補が引数と同じ根',k+'・'+us,f+U[us],g('yr','vr','vr' if k[0]=='入' else 'yr'),old='zr')
        raw('良','N 対',k+'・'+us,f+U[us],g('yr','yr','vr'),old='zr')
# O 2段目。x→z、z→y。p.next.next を変える関数、p.next を変える関数と、2段たどる関数
T2=R('h','p')+'match read(h@next) { None => { u8(0) }, Some(z1) => { '+R('h2','z1')+'match read(h2@next) { None => { u8(0) }, Some(z2) => { BODY }, } }, }'
U2={'2段目と引数':'ap(z2, q, d, c)','引数と2段目':'ap(q, z2, d, c)','1段目と2段目':'ap(z1, z2, d, c)','自分と2段目':'ap(p, z2, d, c)','2段目を読む':'let r9 = ref_from_ptr(read, z2, d); read(r9@k)'}
L2={'2段目に置く':R('g','p')+'match read(g@next) { None => { unit }, Some(z1) => { '+W('w','z1')+'if (c) { store(w@next, SQ); unit } else { unit } }, }; u8(0)',
 '1段目に置く':W('w','p')+'if (c) { store(w@next, SQ); unit } else { unit }; u8(0)',
 '1段目に置いて、その先に置く':W('w','p')+'if (c) { store(w@next, SQ); unit } else { unit }; match read(w@next) { None => { unit }, Some(z1) => { '+W('w2','z1')+'store(w2@next, SO); unit }, }; u8(0)',
 '1段目を飛ばす（x.next = x.next.next）':W('w','p')+'match read(w@next) { None => { unit }, Some(z1) => { '+R('g','z1')+'let b = read(g@next); if (c) { store(w@next, b); unit } else { unit } }, }; u8(0)'}
for via in(0,1):
  for lk,b in L2.items():
    f=f'fn ln(p: ptr<N>, q: ptr<N>, o: ptr<N>, {DP}, c: bool) -> u8 {{ '+b.replace('SQ',SM('q')).replace('SO',SM('o'))+' }\n'
    def t(mark,shape,us,setup,q,o,a,b_,post='',**kw):
        h=f+FN('us',f'p: ptr<N>, q: ptr<N>, {DP}',T2.replace('BODY',U2[us]))
        if via: h+=FN('mid',f'p: ptr<N>, q: ptr<N>, o: ptr<N>, a: ptr<N>, b: ptr<N>, {DP}','let n0 = ln(p, q, o, d, c); us(a, b, d, c)'); call=f'let o = loan_read(d1) {{ |s| mid(xr, {q}, {o}, {a}, {b_}, s, c) }}; '
        else: call=f'let n0 = loan_read(d1) {{ |s| ln(xr, {q}, {o}, s, c) }}; {post}let o = loan_read(d1) {{ |s| us({a}, {b_}, s, c) }}; '
        raw(mark,shape,lk+'・'+us+('・間の関数' if via else ''),h,setup+call,**kw)
    for us in('2段目と引数','引数と2段目'):
        if lk[0]=='2':
            t('悪','O 2段目の候補が引数と同じ根',us,HD('zr','yr'),'vr','vr','xr','vr',old='zr'); t('悪','O2 2段目の前の候補が引数と同じ根',us,HD('zr','yr'),'vr','vr','xr','yr',old='zr')
            t('良','O 対',us,HD('zr','yr'),'yr','yr','xr','vr',old='zr')
        elif 'その先' in lk:
            t('悪','O 2段目の候補が引数と同じ根',us,HD('yr','xr'),'yr','vr','xr','vr',old='zr'); t('良','O 対',us,'','yr','vr','xr','xr',old='zr')
        elif '飛ばす' in lk:   # x→z→y→v。飛ばすと2段目は v
            s0=HD('zr','yr')+HD('yr','vr'); t('悪','O 2段目の候補が引数と同じ根',us,s0,'vr','vr','xr','vr',old='zr'); t('悪','O2 2段目の前の候補が引数と同じ根',us,s0,'vr','vr','xr','yr',old='zr'); t('良','O 対',us,s0,'vr','vr','xr','zr',old='zr')
        else:   # x→z→None、y→v
            t('悪','O 2段目の候補が引数と同じ根',us,HD('zr','xr')+HD('yr','vr'),'yr','yr','xr','vr',old='zr'); t('良','O 対',us,HD('zr','xr')+HD('yr','vr'),'yr','yr','xr','zr',old='zr')
    if lk[0]=='2': t('悪','O3 1段目と2段目が同じ根（輪）','1段目と2段目',HD('zr','yr'),'zr','zr','xr','vr',old='zr'); t('良','O3 対','1段目と2段目',HD('zr','yr'),'vr','vr','xr','vr',old='zr'); t('悪','O4 2段目が自分','自分と2段目',HD('zr','yr'),'xr','xr','xr','vr',old='zr'); t('良','O4 対','自分と2段目',HD('zr','yr'),'vr','vr','xr','vr',old='zr')
    if lk[0]=='2' and not via:
        e=[n for n in 'xyz']; t('悪','O5 2段目の候補が終わっている','2段目を読む',HD('zr','yr'),'vr','vr','xr','zr',post=FIN('v'),old='zr',live='xyz'); t('良','O5 対','2段目を読む',HD('zr','yr'),'yr','yr','xr','zr',post=FIN('v'),old='zr',live='xyz')
# P 新しく確保した物を置き、持ち主を返す
OWNT='struct Kept { r: ptr<N>, a: Allocation }\nstruct Kit { a: Allocation, w: Storage }\n'; MKS={'置く':'store(w@next, Option<ptr<N>>::Some(nr)); ','条件つき':'if (c) { store(w@next, Option<ptr<N>>::Some(nr)); unit } else { unit }; '}
for mk_,st_ in MKS.items():   # 確保は呼ぶ側。関数は、受け取った場所に新しい根を作り、link に置いて返す（確保ごと関数の中に置いて直和で返す形は、mainが定義を断る）
    f=f'fn mkn(p: ptr<N>, kit: Kit, {DP}, c: bool) -> Kept {{ let Kit {{ a: a, w: w0 }} = kit; let np = into_slot<N>(w0); let nr = initialize(np, N {{ k: u8(1), next: {NO}, last: {NO} }}, d); '+W('w','p')+st_+'Kept { r: nr, a: a } }\n'
    nfin='let en = loan_exclusive_read(d1) { |x| destroy(nr, x) }; deallocate(no, erase_slot<N>(en)); '
    def t(mark,shape,us,b,none='u8(0)'): raw(mark,shape,mk_+'・'+us,OWNT+f+U[us],f'let o = match try_allocate_one<N>() {{ None => {{ {none} }}, Some(g) => {{ let OneBacking {{ allocation: ga, raw: gw }} = g; let kp = loan_read(d1) {{ |s| mkn(xr, Kit {{ a: ga, w: gw }}, s, c) }}; let Kept {{ r: nr, a: no }} = kp; {b} }}, }}; ',old='zr')
    for us in('linkの先と引数','引数とlinkの先'):
        use=lambda a,b:f'let v9 = loan_read(d1) {{ |s| us({a}, {b}, s, c) }}; '
        t('悪','P 置いた新しい物と、返した持ち主が同じ根',us,use('xr','nr')+nfin+'v9'); t('良','P 対',us,use('xr','vr')+nfin+'v9')
        if mk_[0]=='条': t('悪','P2 前の候補が引数と同じ根',us,use('xr','zr')+nfin+'v9')
    use=f'let v9 = loan_read(d1) {{ |s| us(xr, zr, s, c) }}; '
    for us in('読む','書く'):
        t('悪','P3 置いた新しい物を終えた後でたどる',us,nfin+use+'v9'); t('良','P3 対',us,use+nfin+'v9')
        t('悪','P4 返った持ち主を終え忘れる',us,use+'v9')
# R 前の link は None。「たどらないから前提は要らない」と言えたのは、置く前だけ
for lk in LN:
    if lk in C.LN2: continue
    f=C.ln(lk)
    for us in('linkの先と引数','引数とlinkの先'):
        g=lambda b_:f'let n0 = loan_read(d1) {{ |s| ln(xr, yr, yr, s, c) }}; let o = loan_read(d1) {{ |s| us(xr, {b_}, s, c) }}; '
        raw('悪','R 前は None、置いた候補が引数と同じ根',lk+'・'+us,f+U[us],g('yr')); raw('良','R 対',lk+'・'+us,f+U[us],g('vr'))
    for us in('読む','書く'):
        g='let n0 = loan_read(d1) { |s| ln(xr, vr, vr, s, c) }; %slet o = loan_read(d1) { |s| us(xr, yr, s, c) }; '
        raw('悪','R2 前は None、置いた候補が終わっている',lk+'・'+us,f+U[us],g%FIN('v'),live='xyz'); raw('良','R2 対',lk+'・'+us,f+U[us],g%FIN('y'),live='xzv')
        raw('悪','R3 前は None、置いた候補が別の Domain',lk+'・'+us,f+U[us],g%'',vd='d2')
# Q 2つの変数から選んだ ptr（P02）。loan_read_ptr で借り直す
def loc(mark,shape,name,body,more=''): L.append((mark,shape,name,'struct S { k: u8, j: u8 }\n'+more+f'export(c) fn go(c: bool, e: bool) -> u8 {{ {body} }}\nfn main() -> unit {{ unit }}\n',''))
PT=lambda x,m='write':f'loan_{m}({x}) {{ |r| ptr_from_ref(r) }}'
V='let x = u8(1); let y = u8(2); let z = u8(3); '
SE={'if':lambda p,q:f'if (c) {{ {p} }} else {{ {q} }}','二重の if':lambda p,q:f'if (c) {{ {p} }} else {{ if (e) {{ {q} }} else {{ {p} }} }}','くり返し':lambda p,q:f'loop (h = {p}, i = u8(0)) {{ if (i < u8(2)) {{ continue({q}, i + u8(1)); }} else {{ break h; }} }}'}
RP=lambda b='read(r)',p='p':f'loan_read_ptr({p}) {{ |r| {b} }}'
if os.environ.get('CAND_ARM'): SE={'片方':(lambda p,q:p) if os.environ['CAND_ARM']=='true' else (lambda p,q:q)}   # 印の確かめ：選ばない
for sn,se in SE.items():
    pq=f'let px = {PT("x")}; let py = {PT("y")}; '; P=pq+f'let p = {se("px","py")}; '
    loc('良','Q 対：選んで借り直す',sn,V+P+RP()); loc('良','Q 対：同じ変数の写しから選ぶ',sn,V+f'let px = {PT("x")}; let py = px; let p = {se("px","py")}; '+RP())
    loc('悪','Q1 候補の片方が終わっている（合流の後）',sn,f'let x = u8(1); let px = {PT("x")}; let p = {{ let y = u8(2); let py = {PT("y")}; {se("px","py")} }}; '+RP())
    loc('悪','Q1 候補の片方が終わっている（逆）',sn,f'let x = u8(1); let px = {PT("x")}; let p = {{ let y = u8(2); let py = {PT("y")}; {se("py","px")} }}; '+RP())
    loc('良','Q1 対',sn,f'let x = u8(1); let px = {PT("x")}; let w = {{ let y = u8(2); let py = {PT("y")}; let p = {se("px","py")}; '+RP()+' }; w')
    for a,b in(('x','前'),('y','後')):
        loc('良','Q2 書く貸出しの間に、候補の片方を借り直す（排他でないので正しい）',sn+'・'+b,V+P+f'loan_write({a}) {{ |b| let v = {RP()}; store(b, u8(9)); v }}')
        loc('悪','Q3 借り直した間に候補の片方を書き、確かめた範囲を使う',sn+'・'+b,V+P+RP(f'let v = read(r); if (v < u8(4)) {{ loan_write({a}) {{ |b| store(b, u8(250)) }}; let v2 = read(r); {AT("v2")} }} else {{ u8(0) }}'))
        loc('悪','Q3b 借り直した間に、選んだ先を読んでから、片方の変数の番号を使う',sn+'・'+b,V+P+RP(f'let v = read(r); if (v < u8(4)) {{ loan_write({a}) {{ |b| store(b, {{v + u8(200)}}) }}; {AT(a)} }} else {{ u8(0) }}'))
        loc('悪','Q4 確かめた後で、候補の片方を書き、読み直す',sn+'・'+b,V+P+f'let v = {RP()}; if (v < u8(4)) {{ loan_write({a}) {{ |b| store(b, u8(250)) }}; let v2 = {RP()}; {AT("v2")} }} else {{ u8(0) }}')
        loc('悪','Q5 範囲を、候補の片方だけが満たす',sn+'・'+b,V.replace(f'let {a} = u8({1 if a=="x" else 2})',f'let {a} = u8(250)')+P+f'let v = {RP()}; '+AT('v'))
    loc('良','Q2 対',sn,V+P+f'loan_write(z) {{ |b| let v = {RP()}; store(b, u8(9)); v }}')
    loc('良','Q3 対',sn,V+P+RP('let v = read(r); if (v < u8(4)) { loan_write(z) { |b| store(b, u8(250)) }; '+AT('v')+' } else { u8(0) }'))
    loc('良','Q4 対',sn,V+P+f'let v = {RP()}; if (v < u8(4)) {{ loan_write(z) {{ |b| store(b, u8(250)) }}; let v2 = {RP()}; {AT("{if (v2 < u8(4)) { v2 } else { u8(0) }}")} }} else {{ u8(0) }}')
    loc('良','Q5 対',sn,V+P+f'let v = {RP()}; '+AT('v'))
    # 変数の根と、Domain の根が混ざる
    HEAP=lambda use:f'let d1 = lifetime_domain(); let x = N {{ k: u8(1), next: {NO}, last: {NO} }}; let px = {PT("x")}; match try_allocate_one<N>() {{ None => {{ finalize_domain(d1); u8(0) }}, Some(g) => {{ let OneBacking {{ allocation: yo, raw: yw }} = g; let yp = into_slot<N>(yw); let yr = loan_read(d1) {{ |s| initialize(yp, N {{ k: u8(1), next: {NO}, last: {NO} }}, s) }}; {use}{FIN("y")}finalize_domain(d1); o }}, }}'
    for a,b in(('px','yr'),('yr','px')):
        loc('悪','Q6 変数と Domain の根から選び、変数として借りる',sn+'・'+a,HEAP(f'let p = {se(a,b)}; let o = loan_read_ptr(p) {{ |r| read(r@k) }}; '),T)
        loc('悪','Q6 変数と Domain の根から選び、Domain で借りる',sn+'・'+a,HEAP(f'let p = {se(a,b)}; let o = loan_read(d1) {{ |s| let r = ref_from_ptr(read, p, s); read(r@k) }}; '),T)
    loc('良','Q6 対：混ぜない',sn,HEAP(f'let p = {se("yr","yr")}; let o = loan_read(d1) {{ |s| let r = ref_from_ptr(read, p, s); read(r@k) }} + loan_read_ptr(px) {{ |r| read(r@k) }}; '),T)
    # 持ち主の変数：選んだ後で片方を渡す（chosen.py の Claim。v は読まず u8(1)）
    HV=lambda u:'match open(u8(1)) { Vacant => { u8(0) }, Sealed(x) => { match open(u8(2)) { Vacant => { shut(x) }, Sealed(y) => { '+f'let px = {PT("x","read")}; let py = {PT("y","read")}; let p = {se("px","py")}; '+u+' }, } }, }'
    CL=lambda n:f'let o{n} = shut({n}); '
    rk='let v = '+RP('u8(1)')+'; '
    for a,b in('xy','yx'): loc('悪','Q7 候補の片方を、渡した後で借り直す',sn+'・'+a,HV(CL(a)+rk+CL(b)+'v'),OWN)
    loc('良','Q7 対',sn,HV(rk+CL('x')+CL('y')+'v'),OWN)
    for a in 'xy': loc('悪','Q8 借り直した間に、候補の片方を渡す',sn+'・'+a,HV('let v = '+RP(CL(a)+'u8(1)')+'; '+CL('y' if a=='x' else 'x')+'v'),OWN)
loc('悪','Q9 前の周の変数を、次の周で借り直す','くり返し','let x = u8(1); let px = '+PT('x')+'; loop (h = px, i = u8(0)) { if (i < u8(2)) { let y = u8(2); let py = '+PT('y')+'; let v = '+RP(p='h')+'; continue(py, i + u8(1)); } else { break u8(0); } }')
loc('良','Q9 対','くり返し','let x = u8(1); let px = '+PT('x')+'; loop (h = px, i = u8(0)) { if (i < u8(2)) { let y = u8(2); let py = '+PT('y')+'; let v = '+RP(p='h')+'; continue(px, i + u8(1)); } else { break u8(0); } }')
if __name__=='__main__': main(L)
