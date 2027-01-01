"""PR 2669：くり返しで運ぶ持ち主を、腕の両方がそのまま返す、片方で変えて返す、確保を挟む。python3 loop69.py 基準 候補"""
import sys,run
from chosen import OWN,COMMON
H=OWN+COMMON+'fn bump(z: Claim) -> Claim { let Claim { root, room, rule } = z; loan_read(rule) { |s| let w = ref_from_ptr(write, root, s); store(w@seal, u8(3)) }; Claim { root: root, room: room, rule: rule } }\n'
INI={'空':('Cabinet::Vacant','close(k)','C',''),'入り':('Cabinet::Sealed(a)','close(k)','C','a'),'分からない':('if (d) { Cabinet::Sealed(a) } else { let o = shut(a); Cabinet::Vacant }','close(k)','C','a'),'Claim':('a','shut(k)','K','a')}
BODY={'両腕そのまま':'if (c) { l } else { l }','確保を挟む':'match open(u8(2)) { Vacant => { l }, Sealed(y) => { let o = shut(y); l }, }','Option を挟む':'match t { None => { l }, Some(x) => { l }, }','そのまま':'l','関数を通す':'ID(l)',
'片方で関数を通す':'if (c) { ID(l) } else { l }','片方で変える':'if (c) { CH(l) } else { l }','両方で変える':'if (c) { CH(l) } else { CH(l) }','確保の腕で変える':'match open(u8(2)) { Vacant => { l }, Sealed(y) => { let o = shut(y); CH(l) }, }','いつも変える':'CH(l)','開いて戻す':'OP(l)','定数の腕':'if (true) { l } else { l }'}
L=[]
for i,(e,end,ty,a) in INI.items():
    for b,t in BODY.items():
        for cn in('c','i == u8(0)'):
            if 'if (c)' not in t and cn!='c': continue
            x=t.replace('if (c)',f'if ({cn})')
            if ty=='C': x=x.replace('ID(l)','cid(l)').replace('CH(l)','cbump(l)').replace('OP(l)','match l { Vacant => { Cabinet::Vacant }, Sealed(z) => { Cabinet::Sealed(z) }, }')
            else: x=x.replace('ID(l)','relay(l)').replace('CH(l)','bump(l)').replace('OP(l)','{ let Claim { root, room, rule } = l; Claim { root: root, room: room, rule: rule } }')
            body=f'let t = if (d) {{ Option<u8>::Some(u8(1)) }} else {{ Option<u8>::None }}; let s = {{ {e} }}; let k = loop (l = s, i = u8(0)) {{ if (i >= u8(3)) {{ break l; }} else {{ unit }}; let n = {{ {x} }}; continue(n, i + u8(1)); }}; {end}'
            if a: body=f'match open(u8(2)) {{ Vacant => {{ u8(0) }}, Sealed(a) => {{ {body} }}, }}'
            L.append((f'{i} {b} {cn}',H+'fn cid(c: Cabinet) -> Cabinet { c }\nfn cbump(c: Cabinet) -> Cabinet { match c { Vacant => { Cabinet::Vacant }, Sealed(z) => { Cabinet::Sealed(bump(z)) }, } }\n'+f'export(c) fn go(c: bool, d: bool) -> u8 {{ {body} }}\nfn main() -> unit {{ unit }}\n'))
if __name__=='__main__':
    for n,t in L:
        R=[run.run(k,t) for k in sys.argv[1:]]; f='失う' if R[0][0]==0 and R[1][0] else '増える' if R[0][0] and R[1][0]==0 else '同じ'
        print(f,n,[(r[0],r[1],r[2],r[3][:20]) for r in R])
