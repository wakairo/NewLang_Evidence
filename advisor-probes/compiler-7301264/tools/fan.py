import subprocess,time,re
H='''struct Out { pos: usize, bad: bool }
fn put(d: span<write,u8>, q: ref<write,Out>, v: u8) -> unit { let p = read(q@pos); if (p < len(d)) { store(element(d, p), v); store(q@pos, p + usize(1)) } else { store(q@bad, true) } }
'''
def gen(k,d,init='o',seq='; '):
    s=H;prev='put'
    for i in range(d):
        s+=f'fn f{i}(d: span<write,u8>, q: ref<write,Out>, v: u8) -> unit {{ '+'; '.join([f'{prev}(d, q, v)']*k)+' }\n';prev=f'f{i}'
    return s+f'export(c) fn go(nonnull d: span<write,u8>, v: u8) -> bool {{ let o = Out {{ pos: usize(0), bad: false }}; loan_write(o) {{ |q| {prev}(d, q, v) }}; let Out {{ pos, bad }} = o; bad }}\nfn main() -> unit {{ unit }}\n'
for v in('d6ccd91','7301264'):
  for k,d in((1,20),(1,100),(2,4),(2,5),(2,6),(2,7),(2,8),(3,3),(3,4),(3,5)):
    open('x.nl','w').write(gen(k,d)); t=time.time()
    q=subprocess.run([f'/tmp/b-{v}/newlangc','--check','x.nl'],capture_output=True,text=True)
    m=re.search(r'\[([A-Z0-9-]+)\]',q.stderr); print(v,k,d,'calls of put',k**d,'OK' if q.returncode==0 else m and m[1],f'{time.time()-t:.2f}')
