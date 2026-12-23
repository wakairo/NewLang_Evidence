import sys,subprocess,os
sys.path.insert(0,'/tmp/w/q')
sys.argv=[sys.argv[0]]+sys.argv[1:]
src=open('/tmp/w/q/pre.py').read().split("P={}")[0]
exec(src)
def alloc(i,T,val,rest): # ordinary allocation around rest
    return f"match try_allocate_one<{T}>() {{ None => {{ unit }}, Some(x{i}) => {{ let OneBacking {{ allocation, raw }} = x{i}; let t{i} = into_slot<{T}>(raw); let z{i} = lifetime_domain(); let y{i} = loan_read(z{i}) {{ |s| initialize(t{i}, {val}, s) }};\n{rest}\nlet w{i} = loan_exclusive_read(z{i}) {{ |z| destroy(y{i}, z) }}; let v{i} = erase_slot<{T}>(w{i}); deallocate(allocation, v{i}); finalize_domain(z{i}); unit }}, }}"
one="struct Node { nx: Option<ptr<Node>>, v: u8 }\n"; oi=lambda i:f"nx: Option<ptr<Node>>::None, v: u8({i})"
three="struct Node { nx: Option<ptr<Node>>, pv: Option<ptr<Node>>, sp: Option<ptr<Node>>, v: u8 }\n"; ti=lambda i:f"nx: Option<ptr<Node>>::None, pv: Option<ptr<Node>>::None, sp: Option<ptr<Node>>::None, v: u8({i})"
gen=None
M={}
shapes={'gen':(nodes.__defaults__[0],nodes.__defaults__[2]),'one':(one,oi),'three':(three,ti)}
extra={'none':("",""),'u8':("",("u8","u8(7)")),'usize':("",("usize","usize(7)")),'plain':("struct Pl { a: u8, b: u16 }\n",("Pl","Pl { a: u8(1), b: u16(2) }")),
'xt':("struct Pl { a: u8, b: u16 }\n",""),'xl':("struct Li { l: Option<ptr<Li>>, q: u16 }\n",("Li","Li { l: Option<ptr<Li>>::None, q: u16(2) }")),'xl1':("struct Li { l: Option<ptr<Li>>, q: u8 }\n",("Li","Li { l: Option<ptr<Li>>::None, q: u8(2) }")),'xlt':("struct Li { l: Option<ptr<Li>>, q: u8 }\n","")
}
for s,(d,ini) in shapes.items():
  for e,(xd,al) in extra.items():
    for n in (1,2):
      body=nodes(n,"" if n==1 else setl('p0','nx',L+'::Some(p1)')+("let l = loan_read(d) { |s| let r = ref_from_ptr(read, p0, s); read(r@nx) }; match l { None => { assert(false); unit }, Some(q) => { let v = loan_read(d) { |s| let r = ref_from_ptr(read, q, s); read(r@v) }; unit }, };\n"),decl=d+xd,init=ini)
      M[f'{s}-{e}-{n}']=body
      if al:
        h,m=body.split("fn main() -> unit {\n")
        inner=m[:m.rindex("}")]
        M[f'{s}-{e}-{n}-out']=h+"fn main() -> unit {\n"+alloc(1,al[0],al[1],inner.rstrip().rstrip()+";")+"\n}\n"
        M[f'{s}-{e}-{n}-fn']=h+"fn other() -> unit {\n"+alloc(1,al[0],al[1],"")+"\n}\nfn main() -> unit { other();\n"+inner+"\n}\n"
  for f in ("u8",'q'):pass
  for k in range(0,5):
    fs=["next","prev","spare","payload"]
    pass
for nm,fs in {'2419':"next, prev, spare",'ren':"a, b, c",'2':"next, prev",'2r':"x, y",'child':"child","nextpayload":"payload",'4':'a, b, c, e'}.items():
  M['d-'+nm]="struct Node { "+', '.join(f"{f.strip()}: Option<ptr<Node>>" for f in fs.split(','))+", payload"[0:0]+", w: u8 }\nfn main() -> unit { unit }\n"
  M['e-'+nm]=M['d-'+nm].replace('w: u8','payload: u8') if nm!='nextpayload' else M['d-'+nm]
os.makedirs('/tmp/w/m/o',exist_ok=True)
sel=sys.argv[2:]
def run(kv):
  k,v=kv
  f=f'/tmp/w/m/o/{k}'; open(f+'.nl','w').write(v)
  r=subprocess.run([sys.argv[1],f+'.nl'],capture_output=True,text=True)
  if r.returncode or not r.stdout.strip(): return k,(r.stderr.strip().splitlines() or ['?'])[0].split('/')[-1][:170]
  open(f+'.c','w').write(r.stdout)
  c=subprocess.run(['/tmp/w/bin/gcc','-std=c17','-O2','-Wall','-Wextra','-Werror','-fsanitize=address,undefined',f+'.c','-o',f+'.x'],capture_output=True,text=True)
  if c.returncode: return k,'CC '+c.stderr[:300]
  x=subprocess.run([f+'.x'],capture_output=True,text=True)
  return k,'native' if x.returncode==0 else f'RUN {x.returncode} {x.stderr[:200]}'
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
res=list(ThreadPoolExecutor(4).map(run,[kv for kv in M.items() if not sel or kv[0] in sel]))
for k,r in res:
  if r!='native': print(k,r)
print(Counter(r=='native' for _,r in res))
