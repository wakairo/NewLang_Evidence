"""python3 runboth.py 基準 候補 I N [上限本数]：公開の全件で合否と診断を比べ、Cが違う物は両方を組んで動かし、終了と出力を比べる"""
import subprocess,os,sys,collections,tempfile
from concurrent.futures import ThreadPoolExecutor
A,B=sys.argv[1:3]; I,N=int(sys.argv[3]),int(sys.argv[4]); fs=[d+'/'+f for d in('/tmp/trk','/tmp/pool') for f in sorted(os.listdir(d))][I::N]
def go(C,d,n):
    open(f'{d}/{n}.c','wb').write(C); q=subprocess.run(['gcc-14','-w','-O0','-fsanitize=address,undefined','-fno-sanitize-recover','-o',f'{d}/{n}',f'{d}/{n}.c'],capture_output=True)
    if q.returncode: return 'Cが組めない'
    try: q=subprocess.run([f'{d}/{n}'],capture_output=True,timeout=10)
    except subprocess.TimeoutExpired: return '終わらない'
    return q.returncode,q.stdout,(b'Sanitizer' in q.stderr or b'runtime error' in q.stderr)
def one(f):
    a,b=[subprocess.run([k,f],capture_output=True) for k in(A,B)]
    if a.returncode!=b.returncode: return f,f'合否が違う {a.returncode}→{b.returncode}'
    if a.stderr!=b.stderr: return f,'診断が違う'
    if a.stdout==b.stdout: return f,'全部同じ'
    with tempfile.TemporaryDirectory() as d: x,y=go(a.stdout,d,'a'),go(b.stdout,d,'b')
    return f,('Cは違い、動きは同じ' if x==y else f'!!! 動きが違う {x!r:.80} {y!r:.80}')+(f'（{x}）' if isinstance(x,str) else '（検査器の報告）' if x[2] else '')
c=collections.Counter()
with ThreadPoolExecutor(4) as p:
    for f,o in p.map(one,fs):
        c[o[:40]]+=1
        if '違う' in o and '同じ' not in o: print(o,f)
print(dict(c))
