"""PR 2669：腕の中で、直和を消費せずに借りて中身を書き換え、同じ値のまま返す。後で中身を添字に使う。python3 inplace69.py newlangc…"""
import sys,run,giveback69 as g
W=lambda v,n:f'loan_read({v}) {{ |r| match r {{ Vacant => {{ unit }}, Sealed(z) => {{ loan_read(z@rule) {{ |s| let p = read(z@root); let w = ref_from_ptr(write, p, s); store(w@seal, u8({n})) }} }}, }} }}'
IN={'if':'if (d) { MOD; k1 } else { k1 }','if 逆':'if (d) { k1 } else { MOD; k1 }','両方':'if (d) { MOD; k1 } else { MOD; k1 }','確保':'match open(u8(2)) { Vacant => { MOD; k1 }, Sealed(y) => { let o1 = shut(y); k1 }, }','確保 逆':'match open(u8(2)) { Vacant => { k1 }, Sealed(y) => { let o1 = shut(y); MOD; k1 }, }','くり返し':'loop (l = k1, i = u8(0)) { if (i < u8(2)) { let n = if (d) { MODL; l } else { l }; continue(n, i + u8(1)); } else { break l; } }'}
END='match k9 { Vacant => { u8(0) }, Sealed(y) => { let v = shut(y); let t = Array<u8,4> { u8(1), u8(2), u8(3), u8(4) }; loan_read(t) { |q| read(element(array_span(q), usize(v))) } }, }'
L=[]
for mk in('Cabinet::Sealed(a)','if (c) { Cabinet::Sealed(a) } else { let o0 = shut(a); Cabinet::Vacant }'):
  for j,jo in IN.items():
    for n in(1,200):
      for f in(0,1):
        x=jo.replace('MODL',W('l',n)).replace('MOD',W('k1',n)); pre='let Claim { root: r0, room: m0, rule: u0 } = a; loan_read(u0) { |s| let w = ref_from_ptr(write, r0, s); store(w@seal, u8(3)) }; let a = Claim { root: r0, room: m0, rule: u0 }; '.replace('let a =','let a2 =')
        m=mk.replace('(a)','(a2)')
        if f: h=f'fn mid(k1: Cabinet, c: bool, d: bool) -> Cabinet {{ {x} }}\n'; x='mid(k1, c, d)'
        else: h=''
        L.append((f'{"分からない" if "if" in mk else "入り"} {j} {n} {"関数の本体" if f else "その場"}','良' if n==1 else '悪',g.H+h+f'export(c) fn go(c: bool, d: bool) -> u8 {{ match open(u8(2)) {{ Vacant => {{ u8(0) }}, Sealed(a) => {{ {pre}let k1 = {m}; let k9 = {x}; {END} }}, }} }}\n'+g.TAIL))
# 直和でなく Claim のまま。欄を借りて書く（直和は、今は腕の中で借りられない）
WC=lambda v,n:f'{{ let p = {v}@root; loan_read({v}@rule) {{ |s| let w = ref_from_ptr(write, p, s); store(w@seal, u8({n})) }} }}'
for j,jo in IN.items():
  for n in(1,200):
    for f in(0,1):
      x=jo.replace('MODL',WC('l',n)).replace('MOD',WC('k1',n)); h=''
      if f: h=f'fn mid(k1: Claim, c: bool, d: bool) -> Claim {{ {x} }}\n'; x='mid(k1, c, d)'
      L.append((f'Claim {j} {n} {"関数の本体" if f else "その場"}','良' if n==1 else '悪',g.H+h+f'export(c) fn go(c: bool, d: bool) -> u8 {{ match open(u8(2)) {{ Vacant => {{ u8(0) }}, Sealed(a) => {{ let Claim {{ root: r0, room: m0, rule: u0 }} = a; loan_read(u0) {{ |s| let w = ref_from_ptr(write, r0, s); store(w@seal, u8(3)) }}; let k1 = Claim {{ root: r0, room: m0, rule: u0 }}; let k9 = {x}; let v = shut(k9); let t = Array<u8,4> {{ u8(1), u8(2), u8(3), u8(4) }}; loan_read(t) {{ |q| read(element(array_span(q), usize(v))) }} }}, }} }}\n'+g.TAIL))
if __name__=='__main__':
    for n,lb,t in L: print(lb,n,*[(r[0],r[1],r[2],r[3][:30]) for r in (run.run(k,t) for k in sys.argv[1:])])
