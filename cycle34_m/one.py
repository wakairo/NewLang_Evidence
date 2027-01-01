import sys
exec(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/forms.py').read().split("bad=0\nfor t,S")[0])
N2=PRE+'''export(c) fn go(p: bool) -> u8 {{ match try_allocate_one<Node>() {{ None => {{ u8(0) }}, Some(g1) => {{ let a0 = mk(g1, u8(1)); let O {{ at: oa, mem: om, life: ol }} = a0; let old = oa; let a = O {{ at: oa, mem: om, life: ol }}; let k = if (p) {{ {A} }} else {{ {B} }}; {after} }}, }} }}
'''
def one(n,A,B,after): print(n,ask(n,N2.format(A=A,B=B,after=after).replace('PRE',''),True))
N2=N2.replace(PRE,PRE.replace('{','{{').replace('}','}}'))
OLD=CO+'let v = loan_read(life) { |s| let r = ref_from_ptr(read, old, s); read(r@v) }; '+END+'v'
RM=AGAIN+'O { at: n, mem: mem, life: life }'
RD2=OPEN+'let l2 = lifetime_domain(); let e = loan_exclusive_read(life) { |z| destroy(at, z) }; let n = loan_read(l2) { |s| initialize(e, Node { next: Option<ptr<Node>>::None, v: u8(7) }, s) }; finalize_domain(life); O { at: n, mem: mem, life: l2 }'
for n,A in(('変える',SET%'5'+PUT),('組み直す',OPEN+PUT),('作り直す',RM),('別Domainで作り直す',RD2)):
  for m,B in(('そのまま','a'),('同じ形',A)):
    one(f'1人 {n}|{m} 使う',A,B,'fin(k)')
    one(f'1人 {n}|{m} 古いptr',A,B,OLD)
one('1人 変える 範囲 正',SET%'5'+PUT,'a',CO+f'let v = {RD}; let u = v + u8(250); '+END+'u')
one('1人 変える 範囲 誤',SET%'5'+PUT,'a',CO+f'let v = {RD}; let u = v + u8(251); '+END+'u')
one('1人 作り直す 範囲 誤',RM,'a',CO+f'let v = {RD}; let u = v + u8(249); '+END+'u')
