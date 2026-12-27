import subprocess,re
O='struct Out { pos: usize, bad: bool }\n'
P=dict(
 full=('let p = read(q@pos); if (p < len(d)) { store(element(d, p), v); store(q@pos, p + usize(1)) } else { store(q@bad, true) }'),
 nobad=('let p = read(q@pos); if (p < len(d)) { store(element(d, p), v); store(q@pos, p + usize(1)) } else { unit }'),
 nostore=('let p = read(q@pos); if (p < len(d)) { store(q@pos, p + usize(1)) } else { unit }'),
 onlydata=('let p = read(q@pos); if (p < len(d)) { store(element(d, p), v) } else { unit }'),
 noif=('store(q@bad, true)'),
 posany=('let p = read(q@pos); store(q@pos, if (p < len(d)) { p + usize(1) } else { p })'),
)
def gen(body,k,d,entry):
    s=O+f'fn put(d: span<write,u8>, q: ref<write,Out>, v: u8) -> unit {{ {body} }}\n';prev='put'
    for i in range(d):
        s+=f'fn f{i}(d: span<write,u8>, q: ref<write,Out>, v: u8) -> unit {{ '+'; '.join([f'{prev}(d, q, v)']*k)+' }\n';prev=f'f{i}'
    if entry=='export': s+=f'export(c) fn go(nonnull d: span<write,u8>, v: u8) -> bool {{ let o = Out {{ pos: usize(0), bad: false }}; loan_write(o) {{ |q| {prev}(d, q, v) }}; let Out {{ pos, bad }} = o; bad }}\nfn main() -> unit {{ unit }}\n'
    elif entry=='exportref': s+=f'export(c) fn go(nonnull d: span<write,u8>, a: usize, v: u8) -> bool {{ let o = Out {{ pos: a, bad: false }}; loan_write(o) {{ |q| {prev}(d, q, v) }}; let Out {{ pos, bad }} = o; bad }}\nfn main() -> unit {{ unit }}\n'
    else: s+=f'fn main() -> unit {{ let a = Array<u8,4>{{u8(0), u8(0), u8(0), u8(0)}}; let o = Out {{ pos: usize(0), bad: false }}; loan_write(a) {{ |w| let d = array_span(w); loan_write(o) {{ |q| {prev}(d, q, u8(7)) }} }}; unit }}\n'
    return s
for n,b in P.items():
  for e in('export','exportref','main'):
    r=[]
    for k,d in((3,4),(3,5),(3,6),(3,12)):
      open('y.nl','w').write(gen(b,k,d,e))
      q=subprocess.run(['/tmp/b-7301264/newlangc','--check','y.nl'],capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]',q.stderr)
      r.append('OK' if q.returncode==0 else m[1] if m else q.stderr[:80])
    print(n,e,r)
