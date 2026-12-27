# `unchecked ref_from_ptr` の ref（約束つき）と、約束の要らない ref（checked）を、同じ相手について混ぜる（#2567、P2の見つけた漏れの仲間）。
#   python3 assumejoin.py 元の写し newlangc…     leak を受理したら !!!（10 / 値 を、約束だけで通している）。ok は、全部 checked の同じ形
import sys,itertools,os,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/../f2558')
HERE=os.path.dirname(os.path.abspath(__file__))+'/../f2558/unref.py'
ARG=sys.argv[:]; exec(open(HERE).read().split("C={")[0]); exec('def run'+open(HERE).read().split('def run')[1].split('for n,t in C.items')[0])
CK='ref_from_ptr(read, a, s)'; UN='unchecked ref_from_ptr(read, p, s)'
J={ # 混ぜ方: {c}=checked {u}=unchecked
'後の方だけ読む':'let r1 = {c}; let r = {u}; {use}','先の方だけ読む':'let r1 = {u}; let r = {c}; {use}',
'合流cu':'let r = if (n < usize(1)) {{ {c} }} else {{ {u} }}; {use}','合流uc':'let r = if (n < usize(1)) {{ {u} }} else {{ {c} }}; {use}',
'名前つき合流cu':'let r1 = {c}; let r2 = {u}; let r = if (n < usize(1)) {{ r1 }} else {{ r2 }}; {use}','名前つき合流uc':'let r1 = {u}; let r2 = {c}; let r = if (n < usize(1)) {{ r1 }} else {{ r2 }}; {use}',
'二段':'let r1 = {c}; let r2 = {u}; let q = if (n < usize(1)) {{ r1 }} else {{ r2 }}; let r = if (n < usize(3)) {{ q }} else {{ r1 }}; {use}',
'uu':'let r1 = {u}; let r2 = {u}; let r = if (n < usize(1)) {{ r1 }} else {{ r2 }}; {use}',
'値の合流':'let r1 = {c}; let r2 = {u}; let k = if (n < usize(1)) {{ read(r1@payload) }} else {{ read(r2@payload) }}; u8(10) / k',
'欄の合流':'let r1 = {c}; let r2 = {u}; let f = if (n < usize(1)) {{ r1@payload }} else {{ r2@payload }}; u8(10) / read(f)',
'くり返し':'let r1 = {c}; let r2 = {u}; loop (i = usize(0), k = read(r1@payload)) {{ let d = u8(10) / k; if (i < usize(2)) {{ continue(i + usize(1), read(r2@payload)); }} else {{ break d; }} }}',
'match':'let r1 = {c}; let r2 = {u}; let o = if (n < usize(1)) {{ Option<u8>::Some(u8(1)) }} else {{ Option<u8>::None }}; let r = match o {{ None => {{ r1 }}, Some(z) => {{ r2 }}, }}; {use}',
}
U={'欄':'u8(10) / read(r@payload)','全体':'let w = read(r); u8(10) / w@payload','欄ref':'let f = r@payload; u8(10) / read(f)','写し':'let t = r; u8(10) / read(t@payload)','約束つきread':'let k = read(r@payload); let j = if (k == u8(0)) { u8(1) } else { k }; u8(10) / j'}
if __name__=='__main__':
    bad=0
    for (jn,j),(un,u) in itertools.product(J.items(),U.items()):
        if '{use}' not in j and un!='欄': continue
        for kind,uu in(('leak',UN),('ok',CK)):
            for th in (0,1): # th: 候補が3つ（a と c が同じ寿命）
                t=z(two(PICK+'let x = loan_read(a_life) { |s| '+j.format(c=CK,u=uu,use=u)+' }; '))
                if th: continue
                R=[run(k,t) for k in ARG[2:]]; guard=un=='約束つきread'
                b=any(str(r).startswith(('OK','受理','0')) or r is True or r==0 for r in R) and kind=='leak' and not guard and jn!='先の方だけ読む'
                bad+=b; print('!!!' if b else '',jn,un,kind,*R)
    print('漏れ',bad)
