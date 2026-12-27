# 数の関係の検査の時間が、大きさでどう伸びるか。python3 grow.py newlangc…（同じ例を並べて比べる）
import subprocess,sys,tempfile,time
BS='loop (lo = usize(0), hi = len(s)) { if (lo < hi) { let mid = lo + { hi - lo } / usize(2); let up = usize(read(element(s, mid))) < n; let l2 = if (up) { mid + usize(1) } else { lo }; let h2 = if (up) { hi } else { mid }; continue(l2, h2); } else { break lo; } }'
CNT='loop (i = usize(0), c = usize(0)) { if (i < len(s)) { let e = if (usize(read(element(s, i))) < n) { c + usize(1) } else { c }; continue(i + usize(1), e); } else { break c; } }'
H='export(c) fn go(nonnull s: span<write,u8>, n: usize, w: usize) -> usize { %s }\n'
def row(k,L,bad): return H%(''.join(f'let r{j} = {L}; let d{j} = len(s) - r{j}; ' for j in range(k))+(f'len(s) - d{k-1} - w' if 0 else ('w - r0' if bad else f'd{k-1}')))
def calls(k,bad): return ''.join(f'fn f{j}(s: span<write,u8>, n: usize) -> usize {{ let r = {BS}; r }}\n' for j in range(k))+H%(''.join(f'let r{j} = f{j}(s, n); let d{j} = len(s) - r{j}; ' for j in range(k))+('w - r0' if bad else f'd{k-1}'))
def chain(k,bad): return 'fn f0(s: span<write,u8>, n: usize) -> usize { let r = '+BS+'; r }\n'+''.join(f'fn f{j}(s: span<write,u8>, n: usize) -> usize {{ let r = f{j-1}(s, n); let q = if (r < len(s)) {{ r + usize(1) }} else {{ r }}; q }}\n' for j in range(1,k))+H%(f'let r = f{k-1}(s, n); '+('w - r' if bad else 'len(s) - r'))
def nest(k,bad):
    o='c'+str(k-1) if k else 'usize(0)'; b=f'if (c{k-1} < len(s)) {{ let v = read(element(s, c{k-1})); unit }} else {{ unit }}; '
    t=None
    for j in reversed(range(k)):
        inner=(t if t else b+f'let z{j+1} = i{j} + usize(1);'); t=f'let z{j} = loop (i{j} = usize(0), c{j} = {"usize(0)" if j==0 else f"i{j-1}"}) {{ if (i{j} < len(s)) {{ {inner} let u{j} = z{j+1} - z{j+1}; continue(i{j} + usize(1), i{j}); }} else {{ break i{j}; }} }};'
    return H%(t+(' w - z0' if bad else ' len(s) - z0'))
F={'並ぶ二分探索':lambda k,b:row(k,BS,b),'並ぶ個数':lambda k,b:row(k,CNT,b),'別々の関数':calls,'関数の鎖':chain,'入れ子':nest}
for nm,f in F.items():
    for k in((1,2,3,4,5) if nm=='入れ子' else (5,10,20,40)):
        for bad in(False,True):
            o=[]
            for c in sys.argv[1:]:
                with tempfile.TemporaryDirectory() as d:
                    open(d+'/a.nl','w').write(f(k,bad)); t=time.time()
                    try: q=subprocess.run([c,'--check',d+'/a.nl'],capture_output=True,text=True,timeout=60); e=q.stderr[q.stderr.find('[')+1:q.stderr.find(']')][:28] if q.returncode else '受理'
                    except subprocess.TimeoutExpired: e='60秒超'
                    o.append(f'{e} {time.time()-t:.2f}秒')
            print(nm,k,'悪' if bad else '良',' | '.join(o),flush=True)
