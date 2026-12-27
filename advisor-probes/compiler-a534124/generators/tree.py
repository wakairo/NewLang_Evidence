import subprocess,re,time
H='''struct Out { pos: usize, bad: bool }
fn put(d: span<write,u8>, q: ref<write,Out>, v: u8) -> unit { let p = read(q@pos); if (p < len(d)) { store(element(d, p), v); store(q@pos, p + usize(1)) } else { store(q@bad, true) } }
'''
def r(s,n):
    open(n,'w').write(s);o=[]
    for v in('old','new'):
        t=time.time();q=subprocess.run([f'/tmp/w/{v}/b/newlangc',n],capture_output=True,text=True);t=time.time()-t
        m=re.search(r'\[([A-Z0-9-]+)\]',q.stderr);o.append(('OK' if q.returncode==0 else m[1])+f' {t:.2f}s')
    return o
# a JSON/varint style writer: each level calls the one below k times
names=['two','four','eight','field','record','table']
for k in (2,3,4):
  for depth in range(1,7):
    s=H; prev='put'
    for n in names[:depth]:
        s+=f'fn {n}(d: span<write,u8>, q: ref<write,Out>, v: u8) -> unit {{ '+'; '.join([f'{prev}(d, q, v)']*k)+' }\n'; prev=n
    s+=f'export(c) fn go(nonnull d: span<write,u8>, v: u8) -> bool {{ let o = Out {{ pos: usize(0), bad: false }}; loan_write(o) {{ |q| {prev}(d, q, v) }}; let Out {{ pos, bad }} = o; bad }}\n'
    x=r(s+'fn main() -> unit { unit }\n',f't{k}_{depth}.nl'); print('fanout',k,'levels',depth,'lines',s.count(chr(10))+1,'put calls',k**depth,x,flush=True)
    if 'LIMIT' in x[1]: break
