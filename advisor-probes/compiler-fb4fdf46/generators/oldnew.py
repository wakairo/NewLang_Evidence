import sys; sys.path.insert(0,'/tmp/w/t')
from funcs import F
import subprocess,re
# same bodies as plain Pank functions: definition only, then called from Pank with lengths 0..5
def plain(s): return re.sub(r'\b(nonnull|cstr) ','',s)
def params(s): return [p.strip() for p in re.match(r'fn f\((.*?)\) ->',plain(s)).group(1).replace('<read,u8>','R').replace('<write,u8>','W').replace('<write,usize>','O').split(',')]
def call(s,a,b,k):
    ps=params(s); w=[p for p in ps if 'spanW' in p]; r=[p for p in ps if 'spanR' in p]
    args=[];ln={}
    for i,p in enumerate(ps):
        if 'spanW' in p: args.append(f'subspan(array_span(q), usize(0), usize({a}))')
        elif 'spanR' in p: args.append(f'subspan(array_span(r), usize(0), usize({b}))')
        elif 'refO' in p: args.append('o')
        else: args.append('u8(1)' if p.endswith('u8') else f'usize({k})')
    c=f'f({", ".join(args)})'; unit='-> unit' in s
    inner=f'{{ {c}; unit }}' if unit else f'{{ let z = {c}; unit }}'
    if any('refO' in p for p in ps): inner='{ loan_write(cell) { |o| '+inner[2:-2]+' } }'
    if r: inner='{ loan_read(a) { |r| '+inner[2:-2]+' } }'
    if w: inner='{ loan_write(b) { |q| '+inner[2:-2]+' } }'
    A='Array<u8,5>{u8(3), u8(1), u8(4), u8(1), u8(5)}'
    return f'fn main() -> unit {{ let a = {A}; let b = {A}; let cell = usize(0); {inner[2:-2]}; unit }}\n'
def chk(b,t):
    open('/tmp/w/t/x.nl','w').write(t); r=subprocess.run([f'/tmp/w/b_{b}/newlangc','--check','/tmp/w/t/x.nl'],capture_output=True,text=True)
    m=re.search(r':(\d+):\d+-\S+ .*?\[([A-Z0-9-]+)\]',r.stderr+r.stdout); return 'OK' if r.returncode==0 else (m.group(1)+':'+m.group(2) if m else (r.stderr+r.stdout)[:150])
T=[0,0]
for n,s in F.items():
    d=[chk(b,plain(s)+'\nfn main() -> unit { unit }\n') for b in('old','new')]; T[0]+=d[0]=='OK'; T[1]+=d[1]=='OK'
    miss=[]
    if d[1]=='OK':
        for a in(0,1,2,5):
            for b in(0,1,2,5):
                for k in(0,1,5):
                    r=chk('new',plain(s)+'\n'+call(s,a,b,k))
                    if r!='OK': miss.append((a,b,k,r))
    print(n,d, 'CALL-REFUSED %d/48 %s'%(len(miss),miss[:2]) if miss else '')
print(T,len(F))
