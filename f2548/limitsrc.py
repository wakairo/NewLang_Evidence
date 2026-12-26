# 絶対に通らない腕の中の危険な操作を、関係のない比較を増やすだけで受理させる（#2538）。
#   python3 limitsrc.py [-v] newlangc…   鎖の長さ × 関係のない比較の本数。OK は受理。
import sys,subprocess,tempfile,itertools,re
def src(chain,noise,op='read(element(s, i))',ret='u8(0)',call=''):
    A=['i']+[f'a{k}' for k in range(chain)]; P='pqrtuvw'; C=[f'i < {A[1]}']+[f'{x} <= {y}' for x,y in zip(A[1:],A[2:])]+[f'{A[-1]} < usize(1)']
    N=[f'{x} <= {y}' for x,y in itertools.permutations(P,2)][:noise]
    b=f'let e = {op};\n unit'
    for c in N+C: b=f'if ({c}) {{ {b} }} else {{ unit }}'
    return f'fn f(s: span<read,u8>, {", ".join(x+": usize" for x in A+list(P))}) -> unit {{ {b} }}\nfn main() -> unit {{ {call}unit }}\n'
def run(k,t):
    with tempfile.TemporaryDirectory() as d:
        open(d+'/i.nl','w').write(t); q=subprocess.run([k,'--check','i.nl'],cwd=d,capture_output=True,text=True)
        if q.returncode: m=re.search(r'\[([A-Z0-9-]+)\]',q.stderr); return m[1] if m else q.stderr[:60]
        e=subprocess.run([k,'--emit-c17-to','o.c','i.nl'],cwd=d,capture_output=True,text=True); return 'OK' if not e.returncode else 'OK/C '+e.stderr[-90:].strip()
if __name__=='__main__':
    a=sys.argv[1:]; v='-v' in a; a=[x for x in a if x!='-v']
    if v: print(src(3,20))
    for op in('read(element(s, i))','i + usize(18446744073709551615)','usize(5) / i','usize(3) - i'):
        for k in a: print(op,k); [print('  鎖',c,[run(k,src(c,n,op)) for n in(0,6,12,20,30,42)]) for c in(1,2,3,4,5)]
