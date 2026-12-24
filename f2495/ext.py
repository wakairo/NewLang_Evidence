# 拡張案の反例のうち、今の仕様の形で近いものを main で試す。bad は危険、ok は対。
from lib import *
M="fn main() -> unit {\n%s\nunit }\n"
MO=lambda T,v:M%f"let o = Option<{T}>::Some({v}); let v = loan_write(o) {{ |w| match w {{ None => {{ u8(0) }}, Some(p) => {{ f(p, w) }}, }} }};"
AR="Array<u8,2>"; F4="fn f(i: usize) -> u8 { let a = Array<u8,4>{u8(1), u8(2), u8(3), u8(4)}; loan_read(a) { |r| let s = array_span(r); let t = subspan(s, usize(0), usize(1)); if (i < len(s)) { %s read(element(s, i)) } else { u8(0) } } }\n"
OP=M%"let a = Array<Option<u8>,2>{Option<u8>::Some(u8(1)), Option<u8>::None}; let v = loan_write(a) { |r| let s = array_span(r); let t = array_span(r); match element(s, usize(0)) { None => { u8(0) }, Some(p) => { BODY }, } };"
C={
# payload の ref と親の write ref を一緒に渡し、親を None にしてから payload を読む
'payload-parent/bad':"fn f(p: ref<read,u8>, w: ref<write,Option<u8>>) -> u8 { store(w, Option<u8>::None); read(p) }\n"+MO('u8','u8(7)'),
'payload-parent/ok':"fn f(p: ref<read,u8>, w: ref<write,Option<u8>>) -> u8 { read(p) }\n"+MO('u8','u8(7)'),
'payload-array/bad':f"fn f(p: ref<read,{AR}>, w: ref<write,Option<{AR}>>) -> u8 {{ let s = array_span(p); store(w, Option<{AR}>::None); read(element(s, usize(0))) }}\n"+MO(AR,AR+"{u8(1), u8(2)}"),
'payload-array/ok':f"fn f(p: ref<read,{AR}>, w: ref<write,Option<{AR}>>) -> u8 {{ let s = array_span(p); read(element(s, usize(0))) }}\n"+MO(AR,AR+"{u8(1), u8(2)}"),
# 要素の payload を持ったまま、重なる span から None を書く
'elem-payload/bad':OP.replace('BODY',"store(element(t, usize(0)), Option<u8>::None); read(p)"),
'elem-payload/ok':OP.replace('BODY',"let k = read(p); k"),
# span の束縛そのものを、短い span に置き換える
'span-restore/bad':F4%"loan_write(s) { |w| store(w, t) };"+M%"let v = f(usize(3));",
'span-restore/ok':F4%""+M%"let v = f(usize(3));",
# 内側の配列の span を外側の束縛へ書き、内側が終わった後に読む
'span-outlive/bad':M%"let a = Array<u8,2>{u8(1), u8(2)}; let v = loan_read(a) { |r| let s = array_span(r); { let b = Array<u8,2>{u8(3), u8(4)}; loan_read(b) { |q| let t = array_span(q); loan_write(s) { |w| store(w, t) } } }; read(element(s, usize(0))) };",
# 貸出の中で、同じ局所を値として使う
'loan-consume/bad':"struct H { ha: Allocation, hr: Storage }\nfn own(g: OneBacking) -> H { let OneBacking { allocation, raw } = g; H { ha: allocation, hr: raw } }\n"+M%"let g = match try_allocate_one<u8>() { None => { return unit; }, Some(g) => { g }, }; let h = own(g); loan_read(h) { |q| let H { ha, hr } = h; deallocate(ha, hr) };",
}
if __name__=='__main__': go(C,limit=1)
