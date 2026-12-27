import subprocess,re,time
S='''struct Out { pos: usize, bad: bool }
fn put(d: span<write,u8>, q: ref<write,Out>, v: u8) -> unit { let p = read(q@pos); if (p < len(d)) { store(element(d, p), v); store(q@pos, p + usize(1)) } else { store(q@bad, true) } }
'''
for n in(20,60,100,150,200,300):
    s=S+f'export(c) fn go(nonnull d: span<write,u8>, v: u8) -> bool {{ let o = Out {{ pos: usize(0), bad: false }}; loan_write(o) {{ |q| '+'; '.join(['put(d, q, v)']*n)+' }; let Out { pos, bad } = o; bad }\nfn main() -> unit { unit }\n'
    open('z.nl','w').write(s)
    for v in('d6ccd91','7301264'):
        t=time.time();q=subprocess.run([f'/tmp/b-{v}/newlangc','--check','z.nl'],capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]',q.stderr); print(n,v,'OK' if q.returncode==0 else m and m[1],f'{time.time()-t:.2f}')
