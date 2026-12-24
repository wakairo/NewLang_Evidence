# 3行目を外せるか：直和の中身から借りたものを渡したまま、親を None にする道。PAY=u8（今動く近い形）、PAY=arr（配列）。
import os,sys,re; from lib import *
NC=os.environ.get('COMPILER',F); PAY=os.environ.get('PAY','u8')
T,V,RD=('u8','u8(7)','read(p)') if PAY=='u8' else ('Array<u8,2>','Array<u8,2>{u8(1), u8(2)}','read(element(array_span(p), usize(0)))')
O=f'Option<{T}>'; R='ref<read,LifetimeDomain>'
CL=f"fn clear(p: ref<read,{T}>, w: ref<write,{O}>) -> u8 {{ store(w, {O}::None); {RD} }}\nfn keep(p: ref<read,{T}>, w: ref<write,{O}>) -> u8 {{ {RD} }}\nfn only(w: ref<write,{O}>) -> unit {{ store(w, {O}::None) }}\n"
CP=f"fn pclear(p: ref<read,{T}>, q: ptr<{O}>, s: {R}) -> u8 {{ let w = ref_from_ptr(write, q, s); store(w, {O}::None); {RD} }}\nfn pkeep(p: ref<read,{T}>, q: ptr<{O}>, s: {R}) -> u8 {{ let w = ref_from_ptr(write, q, s); {RD} }}\n"
VIA="fn via(p: ref<read,%s>, w: ref<write,%s>) -> u8 { %%s(p, w) }\n"%(T,O)
LO=lambda b:"fn main() -> unit {\n"+f"let o = {O}::Some({V}); let v = loan_write(o) {{ |w| match w {{ None => {{ u8(0) }}, Some(p) => {{ {b} }}, }} }};\nunit }}\n"
HP=lambda b:"struct H { ha: Allocation, hr: Storage }\nfn own(g: OneBacking) -> H { let OneBacking { allocation, raw } = g; H { ha: allocation, hr: raw } }\nfn main() -> unit {\n"+f"let g = match try_allocate_one<{O}>() {{ None => {{ return unit; }}, Some(g) => {{ g }}, }}; let H {{ ha, hr }} = own(g); let sl = into_slot<{O}>(hr); let life = lifetime_domain(); let q = loan_read(life) {{ |s| initialize(sl, {O}::Some({V}), s) }};\nlet v = loan_read(life) {{ |s| let r = ref_from_ptr(write, q, s); match r {{ None => {{ u8(0) }}, Some(p) => {{ {b} }}, }} }};\nlet em = loan_exclusive_read(life) {{ |e| destroy(q, e) }}; deallocate(ha, erase_slot<{O}>(em)); finalize_domain(life)\n}}\n"
C={'direct/ok':CL+LO('keep(p, w)'),'direct/bad':CL+LO('clear(p, w)'),
'via/ok':CL+VIA%'keep'+LO('via(p, w)'),'via/bad':CL+VIA%'clear'+LO('via(p, w)'),
'held/ok':CL+LO(f'let k = {RD}; only(w); k'),'held/bad':CL+LO(f'only(w); {RD}'),
'ptr/ok':CP+HP('pkeep(p, q, s)'),'ptr/bad':CP+HP('pclear(p, q, s)'),
'ptr-held/ok':CP+f"fn po(q: ptr<{O}>, s: {R}) -> unit {{ let w = ref_from_ptr(write, q, s); store(w, {O}::None) }}\n"+HP(f'let k = {RD}; po(q, s); k'),
'ptr-held/bad':CP+f"fn po(q: ptr<{O}>, s: {R}) -> unit {{ let w = ref_from_ptr(write, q, s); store(w, {O}::None) }}\n"+HP(f'po(q, s); {RD}'),
'parent-swap/bad':CL+f"fn sw(p: ref<read,{T}>, w: ref<write,{O}>, x: ref<write,{O}>) -> u8 {{ swap(w, x); {RD} }}\n"+LO('sw(p, w, z)').replace('let v = loan_write(o) { |w|',f'let y = {O}::None; let v = loan_write(y) {{ |z| loan_write(o) {{ |w|').replace('} };\nunit','} } };\nunit'),
}
for n,s in C.items():
    p='/tmp/w/r/pa.nl'; open(p,'w').write(s); r=run([NC,'--check',p]); print(n,'|','OK' if not r.returncode else diag(r),flush=True)
