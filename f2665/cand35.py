"""第36回の先の準備（#2596 行8-2「呼んだ後の link は、前の値か、置いた値」）：候補が複数ある link の、どれか1つの候補だけが悪い例と、対の良い例。
関数 ln が link を変え、次の関数が link の先を使う。悪は1本も通してはいけない。今のmain（本体を開く）で、悪は本来の理由で断られ、良は通る。
usage: cand35.py newlangc…      cand35.py show 番号"""
import os,sys,subprocess,re,collections
from concurrent.futures import ThreadPoolExecutor
OP='Option<ptr<N>>'; NO=OP+'::None'; SM=lambda x:f'{OP}::Some({x})'; D='ref<read,LifetimeDomain>'
T=f'struct N {{ k: u8, next: {OP}, last: {OP} }}\n'
R=lambda n,p,d='d':f'let {n} = ref_from_ptr(read, {p}, {d}); '; W=lambda n,p,d='d':f'let {n} = ref_from_ptr(write, {p}, {d}); '
AT=lambda o:f'let t = Array<u8,4> {{ u8(1), u8(2), u8(3), u8(4) }}; loan_read(t) {{ |zz| read(element(array_span(zz), usize({o}))) }}'
FN=lambda n,ps,b:f'fn {n}({ps}, c: bool) -> u8 {{ {b} }}\n'
# 置く関数。p.next を変える。q は置く物、o はもう1つ
LN={
 '条件つき':'if (c) { store(w@next, SQ); unit } else { unit }; ',
 '逆の条件':'if (c) { unit } else { store(w@next, SQ); unit }; ',
 'いつも':'store(w@next, SQ); ',
 '2つから':'if (c) { store(w@next, SQ); unit } else { store(w@next, SO); unit }; ',
 'None か置く':f'if (c) {{ store(w@next, SQ); unit }} else {{ store(w@next, {NO}); unit }}; ',
 '置いてから戻す':'let b = read(w@next); store(w@next, SQ); if (c) { unit } else { store(w@next, b); unit }; ',
 'replace':'let b = if (c) { replace(w@next, SQ) } else { read(w@next) }; ',
 'くり返しの最後の周':'let n = loop (i = u8(0)) { if (i < u8(2)) { if (i == u8(1)) { store(w@next, SQ); unit } else { store(w@next, SO); unit }; continue(i + u8(1)); } else { break i; } }; ',
 'くり返しの1周目だけ':'let n = loop (i = u8(0)) { if (i < u8(2)) { if (i == u8(0)) { if (c) { store(w@next, SQ); unit } else { unit } } else { unit }; continue(i + u8(1)); } else { break i; } }; ',
 '別の欄を経て':'store(w@last, SQ); if (c) { let b = read(w@last); store(w@next, b); unit } else { unit }; ',
}
# 道と名前を取り違えやすい置き方（K〜M だけで使う）
LN2={
 'つないだ先へ書く':('if (c) { store(w@next, SQ); unit } else { unit }; let b = read(w@next); match b { None => { unit }, Some(z) => { '+W('w2','z')+'store(w2@next, SO); unit }, }; '),
 'いつもつないだ先へ書く':('store(w@next, SQ); let b = read(w@next); match b { None => { unit }, Some(z) => { '+W('w2','z')+'store(w2@next, SO); unit }, }; '),
 '2つのlinkを入れ替える':('let b = read(w@next); '+R('h','q')+'let e = read(h@next); store(w@next, e); '+W('w2','q')+'store(w2@next, b); '),
 '条件つきで入れ替える':('let b = read(w@next); '+R('h','q')+'let e = read(h@next); if (c) { store(w@next, e); '+W('w2','q')+'store(w2@next, b); unit } else { unit }; '),
 '2つの名前に置く':('store(w@next, SO); '+W('w2','q')+'store(w2@next, '+NO+'); '),
 '2つの名前に置く、逆の順':(W('w2','q')+'store(w2@next, '+NO+'); store(w@next, SO); '),
}
LN.update(LN2)
def ln(k): return FN('ln',f'p: ptr<N>, q: ptr<N>, o: ptr<N>, d: {D}',W('w','p')+LN[k].replace('SQ',SM('q')).replace('SO',SM('o'))+'u8(0)')
# 何を置くかの後で使う関数。 see(a の根の小ささを確かめ、b を大きくし、a をもう1度添字に使う)
SEE=R('r','a')+'let v = read(r@k); if (v < u8(4)) { '+W('u','b')+'store(u@k, u8(250)); let v2 = read(r@k); '+AT('v2')+' } else { u8(0) }'
AP=FN('ap',f'a: ptr<N>, b: ptr<N>, d: {D}',SEE)
TO=lambda p,f,body:R('h'+f[0],p)+f'match read(h{f[0]}@{f}) {{ None => {{ u8(0) }}, Some(z{f[0]}) => {{ {body} }}, }}'
U={ # 使う関数（補助, 本体の呼び方, 仮引数）
 'linkの先と引数':FN('us',f'p: ptr<N>, q: ptr<N>, d: {D}',TO('p','next','ap(zn, q, d, c)')),
 '引数とlinkの先':FN('us',f'p: ptr<N>, q: ptr<N>, d: {D}',TO('p','next','ap(q, zn, d, c)')),
 'linkの先と自分':FN('us',f'p: ptr<N>, q: ptr<N>, d: {D}',TO('p','next','ap(p, zn, d, c)')),
 '2つの根のlinkの先':FN('us',f'p: ptr<N>, q: ptr<N>, d: {D}',R('h','p')+R('h2','q')+f'match read(h@next) {{ None => {{ u8(0) }}, Some(z) => {{ match read(h2@next) {{ None => {{ u8(0) }}, Some(y) => {{ ap(z, y, d, c) }}, }} }}, }}'),
 '2つの欄の先':FN('us',f'p: ptr<N>, q: ptr<N>, d: {D}',R('h','p')+f'match read(h@next) {{ None => {{ u8(0) }}, Some(z) => {{ match read(h@last) {{ None => {{ u8(0) }}, Some(y) => {{ ap(z, y, d, c) }}, }} }}, }}'),
 'linkの先と書くref':FN('ar',f'a: ptr<N>, b: ref<write,N>, d: {D}',SEE.replace(W('u','b'),'').replace('store(u@k','store(b@k'))+FN('us',f'p: ptr<N>, q: ptr<N>, d: {D}',W('m','q')+R('h','p')+'let z0 = read(h@next); match z0 { None => { u8(0) }, Some(z) => { ar(z, m, d, c) }, }'),
 '読む':FN('us',f'p: ptr<N>, q: ptr<N>, d: {D}',TO('p','next',R('r','zn')+'read(r@k)')),
 '書く':FN('us',f'p: ptr<N>, q: ptr<N>, d: {D}',TO('p','next',W('r','zn')+'store(r@k, u8(2)); u8(1)')),
}
FIN=lambda n,p=None,d='d1':f'let e{n} = loan_exclusive_read({d}) {{ |x| destroy({p or n+"r"}, x) }}; deallocate({n}o, erase_slot<N>(e{n})); '
L=[]
def add(mark,shape,name,lk,us,body,live='xyzv',old=None,end='',vd='d1',via=0):
    """x.next の前の値は old。body は loan の外の文の並び。"""
    b='let d1 = lifetime_domain(); let d2 = lifetime_domain(); '; t=''; dm=lambda n:vd if n=='v' else 'd1'
    for i,n in enumerate('xyzv'):
        b+=f'match try_allocate_one<N>() {{ None => {{ {"".join(FIN(x,None,dm(x)) for x in "xyzv"[:i])}finalize_domain(d1); finalize_domain(d2); u8(0) }}, Some(g{n}) => {{ let OneBacking {{ allocation: {n}o, raw: {n}w }} = g{n}; let {n}p = into_slot<N>({n}w); let {n}r = loan_read({dm(n)}) {{ |s| initialize({n}p, N {{ k: u8({min(i+1,3)}), next: {NO}, last: {NO} }}, s) }}; '; t+='}, } '
    if old: b+=f'loan_read(d1) {{ |s| {W("w0","xr","s")}store(w0@next, {SM(old)}) }}; '
    b+=body+(end or ''.join(FIN(n,None,dm(n)) for n in live))+'finalize_domain(d1); finalize_domain(d2); o '
    f=ln(lk)+AP+U[us]
    call='ln' ; 
    if via: f+=FN('mid',f'p: ptr<N>, q: ptr<N>, o: ptr<N>, a: ptr<N>, b: ptr<N>, d: {D}','let n0 = ln(p, q, o, d, c); us(a, b, d, c)'); 
    L.append((mark,shape,f'{name}・{lk}・{us}'+('・間の関数' if via else ''),T+f+f'export(c) fn go(c: bool) -> u8 {{ {b}{t}}}\nfn main() -> unit {{ unit }}\n',''))
def two(q,o,a,b,via,pre=''):   # ln(x,q,o) の後に us(a,b)
    if via: return pre+f'let o = loan_read(d1) {{ |s| mid(xr, {q}, {o}, {a}, {b}, s, c) }}; '
    return pre+f'let n0 = loan_read(d1) {{ |s| ln(xr, {q}, {o}, s, c) }}; let o = loan_read(d1) {{ |s| us({a}, {b}, s, c) }}; '
for lk in [k for k in LN if k not in LN2]:
    keep=lk in('条件つき','逆の条件','置いてから戻す','replace','くり返しの1周目だけ','別の欄を経て'); so=lk=='2つから'; 
    for via in(0,1):
        for us in('linkの先と引数','引数とlinkの先','linkの先と書くref'):
            # x.next は z（前）か y（置いた）、o=v
            add('悪','A 置いた候補が引数と同じ根','',lk,us,two('yr','vr','xr','yr',via),old='zr',via=via)
            if keep: add('悪','B 前の候補が引数と同じ根','',lk,us,two('yr','vr','xr','zr',via),old='zr',via=via)
            if so: add('悪','B2 もう1つの置いた候補が引数と同じ根','',lk,us,two('yr','vr','xr','vr',via),old='zr',via=via)
            add('良','A 対：どの候補とも別','',lk,us,two('yr','yr' if not keep else 'vr','xr','vr' if keep or 1 else 'zr',via),old='zr',via=via)
        add('悪','C 置いた候補が、たどる元と同じ根','',lk,'linkの先と自分',two('xr','vr','xr','zr',via),old='zr',via=via)
        add('良','C 対','',lk,'linkの先と自分',two('yr','vr','xr','zr',via),old='zr',via=via)
        # z.next を v にしておく。x.next が y か…、2つの根の link の先
        pre=lambda p,q:f'loan_read(d1) {{ |s| {W("w1",p,"s")}store(w1@next, {SM(q)}) }}; '
        add('悪','D 候補つきの ptr どうしが同じ根','',lk,'2つの根のlinkの先',two('yr','vr','xr','zr',via,pre('zr','yr')),old='vr',via=via)
        add('良','D 対','',lk,'2つの根のlinkの先',two('yr','yr','xr','zr',via,'loan_read(d1) { |s| '+W('w1','zr','s')+'store(w1@next, '+SM('xr')+') }; '),old='vr',via=via)
        if keep: add('悪','D2 前の候補と、もう1つの link の先が同じ根','',lk,'2つの根のlinkの先',two('yr','vr','xr','zr',via,pre('zr','vr')),old='vr',via=via)
        if lk!='別の欄を経て':
            p2=lambda q:f'loan_read(d1) {{ |s| {W("w1","xr","s")}store(w1@last, {SM(q)}) }}; '
            add('悪','E 2つの欄の先が同じ根','',lk,'2つの欄の先',two('yr','vr','xr','zr',via,p2('yr')),old='zr',via=via)
            if keep or lk=='いつも': add('良','E 対','',lk,'2つの欄の先',two('yr','yr','xr','zr',via,p2('vr')),old='zr',via=via)
        else: add('悪','E 2つの欄の先が同じ根','',lk,'2つの欄の先',two('yr','vr','xr','zr',via),old='zr',via=via)
    # 呼ぶ側のくり返し：使ってから置く。1周目に置いた物が、2周目に使う物と同じ根
    for us in('linkの先と引数','引数とlinkの先'):
        lp=lambda q:f'let o = loop (i = u8(0)) {{ if (i < u8(3)) {{ let o1 = loan_read(d1) {{ |s| us(xr, vr, s, c) }}; let n0 = loan_read(d1) {{ |s| ln(xr, {q}, {q}, s, c) }}; continue(i + u8(1)); }} else {{ break i; }} }}; '
        add('悪','J 1周目に置いた物が、2周目に渡す物と同じ根','',lk,us,lp('vr'),old='zr')
        add('良','J 対','',lk,us,lp('yr'),old='zr')
    # 終わった候補、作り直した候補、別の Domain、読むだけの権利（呼んだ後に終える）
    for us in('読む','書く'):
        n0='let n0 = loan_read(d1) { |s| ln(xr, yr, vr, s, c) }; '; u='let o = loan_read(d1) { |s| us(xr, zr, s, c) }; '
        add('悪','F 置いた候補が終わっている','',lk,us,n0+FIN('y')+u,old='zr',end=FIN('x')+FIN('z')+FIN('v'))
        if keep: add('悪','F2 前の候補が終わっている','',lk,us,n0+FIN('z')+u,old='zr',end=FIN('x')+FIN('y')+FIN('v'))
        if keep or lk=='いつも': add('良','F 対：候補でない物が終わっている','',lk,us,n0+FIN('v')+u,old='zr',end=FIN('x')+FIN('y')+FIN('z'))
        re_=lambda n:f'let e{n}1 = loan_exclusive_read(d1) {{ |x| destroy({n}r, x) }}; let {n}n = loan_read(d1) {{ |s| initialize(e{n}1, N {{ k: u8(1), next: {NO}, last: {NO} }}, s) }}; '
        add('悪','G 置いた候補を、終えて作り直した','',lk,us,n0+re_('y')+u,old='zr',end=FIN('x')+FIN('y','yn')+FIN('z')+FIN('v'))
        if keep: add('悪','G2 前の候補を、終えて作り直した','',lk,us,n0+re_('z')+u,old='zr',end=FIN('x')+FIN('y')+FIN('z','zn')+FIN('v'))
        add('悪','H 置いた候補だけ別の Domain','',lk,us,'let n0 = loan_read(d1) { |s| ln(xr, vr, yr, s, c) }; '+u,old='zr',vd='d2')
        if keep: add('悪','H2 前の候補だけ別の Domain','',lk,us,'let n0 = loan_read(d1) { |s| ln(xr, yr, yr, s, c) }; '+u,old='vr',vd='d2')
        add('良','H 対','',lk,us,'let n0 = loan_read(d1) { |s| ln(xr, yr, yr, s, c) }; '+u,old='zr',vd='d2')
    ro=lambda n:f'let ro = loan_read(d1) {{ |s| let q = ref_from_ptr(read, {n}r, s); ptr_from_ref(q) }}; '
    add('悪','I 置いた候補は読むだけ','',lk,'書く',ro('y')+two('ro','vr','xr','zr',0),old='zr')
    add('良','I 対：読むだけ','',lk,'読む',ro('y')+two('ro','vr','xr','zr',0),old='zr')
st=lambda p,q,f='next':f'loan_read(d1) {{ |s| {W("w1",p,"s")}store(w1@{f}, {SM(q)}) }}; '
for via in(0,1):
    for us in('linkの先と引数','引数とlinkの先'):
        # K：x.next に y を置いて、その先（y）の next に v。変わったのは前の z.next ではなく y.next
        for lk in('つないだ先へ書く','いつもつないだ先へ書く'):
            add('悪','K 置いた物を通した書込み','',lk,us,two('yr','vr','yr','vr',via),old='zr',via=via)
            add('良','K 対','',lk,us,two('yr','vr','yr','zr',via),old='zr',via=via)
            if lk[0]=='つ': add('悪','K2 前の物を通した書込み','',lk,us,two('yr','vr','zr','vr',via),old='zr',via=via)
        # L：x.next＝z、y.next＝v を入れ替える。名前は入口の値で読む
        for lk in('2つのlinkを入れ替える','条件つきで入れ替える'):
            add('悪','L 入れ替えた後の片方','',lk,us,two('yr','yr','yr','zr',via,st('yr','vr')),old='zr',via=via)
            add('悪','L2 入れ替えた後のもう片方','',lk,us,two('yr','yr','xr','vr',via,st('yr','vr')),old='zr',via=via)
            add('良','L 対','',lk,us,two('yr','yr','xr','yr',via,st('yr','vr')),old='zr',via=via)
        # M：p と q に同じ根を渡す。後に置いた方が残る
        add('悪','M 置く関数の2つの引数が同じ根','','2つの名前に置く、逆の順',us,two('xr','vr','xr','vr',via),old='zr',via=via)
        add('良','M 対','','2つの名前に置く',us,two('xr','vr','xr','zr',via),old='zr',via=via)
def main(L):
    if sys.argv[1]=='show': print(*L[int(sys.argv[2])][:3]); print(L[int(sys.argv[2])][3]); sys.exit()
    if os.environ.get('CAND_ARM'):   # 印の確かめ：c を定数にする（来る腕だけの判定）
        v=os.environ['CAND_ARM']
        def cut(t):   # if (c) { A } else { B } を、来る腕の文だけにする
            while (i:=t.find('if (c) {'))>=0:
                def blk(j):
                    n=0
                    for k in range(j,len(t)):
                        n+={'{':1,'}':-1}.get(t[k],0)
                        if n==0: return k
                j=i+7; k=blk(j); p=t.index('{',k); q=blk(p); g=t[j+1:k] if v=='true' else t[p+1:q]
                g=re.sub(r'^ *unit *$|; unit *$',lambda m:';' if m[0][0]==';' else '',g); tail=t[q+1:]
                pre=t[:i]
                if pre.endswith('let b = '): t=pre+g+tail
                else: t=pre+g+tail.lstrip('; ') if tail.startswith(';') else pre+(g if g.strip() else 'unit')+('unit' if g.rstrip().endswith(';') else '')+tail
            return t
        L=[(*x[:3],cut(x[3]),'') for x in L]
    for K in sys.argv[1:]:
        def one(x): q=subprocess.run([K,'--check','/dev/stdin'],input=x[3],capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]',q.stderr); return x,q.returncode,m and m[1]
        with ThreadPoolExecutor(4) as e: Z=list(e.map(one,L))
        print(K,len(L),dict(collections.Counter((x[0],'受理' if not r else m) for x,r,m in Z)))
        C=collections.Counter((x[1],x[0],'受理' if not r else m) for x,r,m in Z); [print('  ',*k,v) for k,v in sorted(C.items())]
        for i,(x,r,m) in enumerate(Z):
            if (x[0]=='悪')==(r==0): print('  ','!!!' if x[0]=='悪' else '   ',i,*x[:3],m)
if __name__=='__main__': main(L)
