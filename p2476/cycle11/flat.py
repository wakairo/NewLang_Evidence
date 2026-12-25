"""Rounds of: take two linked nodes, choose which to keep, release it, all in one block. usage: flat.py COMPILER"""
import subprocess,re,os,time,sys
H="struct Node { next: Option<ptr<Node>>, payload: u8, }\nfn chance() -> bool { match try_allocate_one<u8>() { None => { false }, Some(b) => { let OneBacking { allocation, raw } = b; deallocate(allocation, raw); true }, } }\n"
D=lambda v:f"{{ let OneBacking {{ allocation, raw }} = {v}; deallocate(allocation, raw); unit }};"
C=f"fn choose(keep: bool, first: OneBacking, second: OneBacking) -> OneBacking {{ if (keep) {{ {D('second')} first }} else {{ {D('first')} second }} }}\n"
A=lambda v,back:f"let {v} = match try_allocate_one<Node>() {{ None => {{ {back} return unit; }}, Some(b) => {{ b }}, }};\n"
def r(k,last=''):return A(f'x{k}',last)+A(f'y{k}',D(f'x{k}')+last)+f"let f{k} = chance(); let p{k} = choose(f{k}, x{k}, y{k});\n"
S={
'GOOD each round released':lambda n:''.join(r(k)+D(f'p{k}') for k in range(n)),
'BAD last round leaks':lambda n:''.join(r(k)+(D(f'p{k}') if k<n-1 else '') for k in range(n)),
'BAD last round releases twice':lambda n:''.join(r(k)+D(f'p{k}')+(D(f'p{k}') if k==n-1 else '') for k in range(n)),
'BAD last round releases the loser':lambda n:''.join(r(k)+D(f'p{k}')+(D(f'x{k}') if k==n-1 else '') for k in range(n)),
'GOOD all kept to the end':lambda n:''.join(r(k,''.join(D(f'p{j}') for j in range(k))) for k in range(n))+''.join(D(f'p{k}') for k in range(n)),
}
for name,g in S.items():
    print('##',name)
    for n in (1,2,4,8):
        f='/tmp/w/flat.nl';open(f,'w').write(H+C+"fn main() -> unit { "+g(n)+" unit }\n");o=[]
        for m in '012':
            t=time.perf_counter();p=subprocess.run([sys.argv[1],f],capture_output=True,text=True,env=dict(os.environ,NLPROTO=m,NLSTAT='1'));t=time.perf_counter()-t
            st=re.findall(r'walks=(\d+) trials=(\d+) closed=(\d+) rounds=(\d+)',p.stderr)
            o.append(f"{p.returncode} {(re.findall(r'\[([A-Z][A-Z0-9-]+)\]:',p.stderr) or ['ok'])[0]} {t*1000:.0f}ms {'/'.join(st[-1]) if st else ''}")
        print(n,' | '.join(o),flush=True)
