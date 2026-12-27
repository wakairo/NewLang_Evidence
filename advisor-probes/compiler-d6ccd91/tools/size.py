import subprocess,resource,sys,time,os,re
P='/home/user/prev/advisor-probes/compiler-a534124/inputs/'
H='''struct Out { pos: usize, bad: bool }
fn put(d: span<write,u8>, q: ref<write,Out>, v: u8) -> unit { let p = read(q@pos); if (p < len(d)) { store(element(d, p), v); store(q@pos, p + usize(1)) } else { store(q@bad, true) } }
'''
F=[P+'two_parsers_765_lines.nl']
for k,d in((3,5),(3,6),(4,4),(4,5)):
    s=H;prev='put'
    for n in ['two','four','eight','field','record','table'][:d]:
        s+=f'fn {n}(d: span<write,u8>, q: ref<write,Out>, v: u8) -> unit {{ '+'; '.join([f'{prev}(d, q, v)']*k)+' }\n';prev=n
    s+=f'export(c) fn go(nonnull d: span<write,u8>, v: u8) -> bool {{ let o = Out {{ pos: usize(0), bad: false }}; loan_write(o) {{ |q| {prev}(d, q, v) }}; let Out {{ pos, bad }} = o; bad }}\nfn main() -> unit {{ unit }}\n'
    f=f'/tmp/w/t{k}_{d}.nl';open(f,'w').write(s);F.append(f)
F+=[f'/tmp/w/archive/cycle18-plain/{n}.nl' for n in('again/json','again/sheet')]
for f in F:
  for b in sys.argv[1:]:
    t=time.time();p=subprocess.Popen([f'/tmp/{b}/newlangc','--check',f],stderr=subprocess.PIPE,stdout=subprocess.DEVNULL,preexec_fn=lambda:resource.setrlimit(resource.RLIMIT_AS,(9<<30,)*2))
    e=p.stderr.read().decode();_,st,ru=os.wait4(p.pid,0);m=re.search(r'\[([A-Z0-9-]+)\]',e)
    print(os.path.basename(f),b,'OK' if st==0 else (m[1] if m else st),f'{time.time()-t:.2f}s {ru.ru_maxrss//1024}MB',flush=True)
