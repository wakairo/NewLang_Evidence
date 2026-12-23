import subprocess,time,os,tempfile,sys
C='/tmp/tb/newlangc'; M='/tmp/b6/newlangc'
src=open('/tmp/x/g6.py').read().split("L='L'; base=")[0].replace("N=sys.argv[1]; NAT='native' in sys.argv; ","")
g={'__file__':'/tmp/x/g6.py'}; exec(src,g); V=g['V']; L='L'
def go(tag,t):
    p=tempfile.mktemp('.nl'); open(p,'w').write(t); o=[]
    for c in(M,C):
        a=time.time()
        try: r=subprocess.run([c,p],capture_output=True,text=True,timeout=60)
        except subprocess.TimeoutExpired: o.append('T>60'); continue
        d=r.stderr[r.stderr.find('['):][:70].strip() if r.returncode else 'C'; x=''
        if r.returncode==0:
            open(p+'.c','w').write(r.stdout); k=subprocess.run(['gcc-14','-std=c17','-O0','-Wall','-Wextra','-Werror','-Wpedantic',p+'.c','-o',p+'.x'],capture_output=True); x='native' if k.returncode==0 and subprocess.run([p+'.x']).returncode==0 else 'BAD'
        o.append(f"{d}/{x} {time.time()-a:.1f}s")
    print(tag,'| main',o[0],'| new',o[1],flush=True)
for n in(2,4,8,16,32,33): go(f'linked nodes at once {n}',V([('nx',L),('pv',L),('v','u8')],nodes=n).main(body=lambda s:''.join(s.setl(i,s.nx,i+1) for i in range(s.n-1))))
one="match try_allocate_one<T>() { None => { unit }, Some(g) => { let OneBacking { allocation, raw } = g; let s = into_slot<T>(raw); let d = lifetime_domain(); let p = loan_read(d) { |q| initialize(s, V, q) }; let e = loan_exclusive_read(d) { |z| destroy(p, z) }; let r = erase_slot<T>(e); deallocate(allocation, r); finalize_domain(d); unit }, };\n"
u=one.replace('T>','u8>').replace(' V,',' u8(7),'); N=one.replace('T>','Node>').replace(' V,',' Node { nx: Option<ptr<Node>>::None, v: u8(3) },')
D='struct Node { nx: Option<ptr<Node>>, v: u8 }\n'
for k in(1,16,64,65,128): go(f'in a row {k} u8','fn main() -> unit {\n'+u*k+'unit }\n')
for k in(1,16,64,65): go(f'in a row {k} linked',D+'fn main() -> unit {\n'+N*k+'unit }\n')
go('mixed u8 then linked',D+'fn main() -> unit {\n'+u+N+'unit }\n'); go('mixed linked then u8',D+'fn main() -> unit {\n'+N+u+'unit }\n')
go('mixed in two functions',D+'fn f() -> unit {\n'+u+'unit }\nfn main() -> unit {\nf();\n'+N+'unit }\n')
