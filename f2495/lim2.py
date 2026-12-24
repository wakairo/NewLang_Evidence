# 値の上限（4,096）と一次式の上限の前後で、最後に置いた壊れた使用を受理しないか
from lib import *
A4="Array<u8,4>{u8(1), u8(2), u8(3), u8(4)}"
def s(n,bad,m): 
    x='j' if bad else 'i'
    if m=='val': b='let q = i; '*0+''.join(f'let v{t} = i; ' for t in range(n))+f'if (v{n-1} < usize(4)) {{ loan_read(a) {{ |r| read(element(array_span(r), {x})) }} }} else {{ u8(0) }}'
    if m=='chain': b=''.join(f'if (v{t} <= v{t+1}) {{ ' for t in range(n))+f'if (v{n} < usize(4)) {{ loan_read(a) {{ |r| read(element(array_span(r), {"v0" if not bad else "j"})) }} }} else {{ u8(0) }}'+' } else { u8(0) }'*n
    ps=', '.join(f'v{t}: usize' for t in range(n+1)) if m=='chain' else 'i: usize'
    ar=', '.join('usize(1)' for _ in range(n+1)) if m=='chain' else 'usize(1)'
    return f'fn f({ps}, j: usize) -> u8 {{ let a = {A4}; {b} }}\nfn main() -> unit {{ let r = f({ar}, usize(9)); unit }}\n'
def one1(a):
    m,n,b=a; p=f'r/l{m}{n}{b}.nl'; open(p,'w').write(s(n,b,m)); r=run([F,'--check',p],timeout=50); return m,n,'bad' if b else 'ok',r.returncode,(re.search(r'\[([\w-]+)\]',r.stderr) or [0,r.stderr[:60]])[1]
with cf.ThreadPoolExecutor(4) as ex:
    for x in ex.map(one1,[('val',n,b) for n in (100,500,1000,1300,2000,2030,2040,2047,2050,4090,4100) for b in (0,1)]+[('chain',n,b) for n in (5,6,7,8,9,12) for b in (0,1)]): print(*x)
