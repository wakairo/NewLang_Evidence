import sys,os,re
sys.path.insert(0,'/tmp/m'); from me import run
from concurrent.futures import ThreadPoolExecutor
os.makedirs('/tmp/m/sc',exist_ok=True)
M='fn main() -> unit { unit }\n'
def scan(i,lines=1):
    return f'''fn scan{i}(b: span<read,u8>, from: usize) -> usize {{
    loop (at = from) {{
        if (at >= len(b)) {{ return at; }} else {{ unit }};
        let c = read(element(b, at));
        if (c > u8(32) && c != u8(127)) {{
            continue(at + usize(1));
        }} else {{
            return at;
        }}
    }}
}}
'''
def step(i): return f'''fn step{i}(a: u32, b: u32) -> u32 {{
    let low = if (a < b) {{ a }} else {{ b }};
    let high = if (a < b) {{ b }} else {{ a }};
    if (low < u32(1000)) {{
        low + u32({i})
    }} else {{
        high
    }}
}}
'''
def p(k):
    s=open('p1.nl').read()
    names=re.findall(r'^(?:unchecked )?(?:export\(c\) )?(?:fn|struct|sum) (\w+)',s,re.M)
    out=s
    for j in range(1,k):
        t=re.sub(r'\b('+'|'.join(names)+r')\b',r'\1_%d'%j,s)
        out+='\n'.join(l for l in t.split('\n') if 'extern(c' not in l or l.startswith('export'))
    return out
G={
 'pico':[(k,p(k)) for k in (1,2,3)],
 'scan':[(k,''.join(map(scan,range(k)))+M) for k in (15,30,60,120)],
 'step':[(k,''.join(map(step,range(k)))+M) for k in (15,30,60,120)],
 'called':[(k,''.join(map(step,range(k)))+'fn main() -> unit { '+' '.join(f'let r{i} = step{i}(u32(1), u32(2));' for i in range(k))+' unit }\n') for k in (15,30,60,120)],
 'onelets':[(k,'fn f(a0: u32) -> u32 {\n'+''.join(f'    let a{i+1} = a{i} % u32({i+3});\n' for i in range(k))+f'    a{k}\n}}\n'+M) for k in (125,250,500,1000)],
}
G['scan']+=[(k,''.join(map(scan,range(k)))+M) for k in (240,480,960)];G['step']+=[(k,''.join(map(step,range(k)))+M) for k in (240,480,960)]
sel=sys.argv[2:] or G
jobs=[]
for g in sel:
    for k,t in G[g]:
        f=f'/tmp/m/sc/{g}{k}.nl'; open(f,'w').write(t); jobs.append((g,k,t.count('\n'),f))
with ThreadPoolExecutor(3) as x:
    for j,r in zip(jobs,x.map(lambda j:run(sys.argv[1],j[3]),jobs)): print(*j[:3],{k:v for k,v in r.items() if v})
