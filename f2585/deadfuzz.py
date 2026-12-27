# 「来ない」と示した腕を受理する変更（#2567、7695c701）の乱数。腕の1つに `usize(1) / usize(0)` を入れる。受理したら「誰も来ない」と言ったのと同じなので、動かして落ちたら誤受理。
#   python3 deadfuzz.py newlangc 開始 終了 [alias]     本体は f2570/unreachable/deadrand.py の gen。alias は、仮引数どうしが同じ物を指す呼出しも作る
#   元のプログラムも断る物は数えない。1つの種で、腕を1つずつ全部試す
import sys,os,re,random,subprocess,tempfile,collections
from concurrent.futures import ProcessPoolExecutor
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H+'/../f2570/unreachable')
from deadrand import gen
SLOW=[]
Z='let zero = usize(1) / usize(0); '
def ck(k,t,d,run):
    open(d+'/i.nl','w').write(t)
    if not run:
        try: return subprocess.run([k,'--check','i.nl'],cwd=d,capture_output=True,timeout=20).returncode
        except subprocess.TimeoutExpired: SLOW.append(1); os.environ.get('SLOW') and open(os.environ['SLOW'],'w').write(t); return 'TIME'
    if subprocess.run([k,'--emit-c17-to','o.c','i.nl'],cwd=d,capture_output=True).returncode: return 'EMIT'
    if subprocess.run('gcc-14 -w -std=c17 -O0 -fsanitize=undefined -fno-sanitize-recover=all o.c -o x',shell=True,cwd=d,capture_output=True).returncode: return 'CC'
    return subprocess.run([d+'/x'],capture_output=True,timeout=20).returncode
def go(a):
    k,s,al=a; t=gen(s,al); c=collections.Counter(); bad=[]
    with tempfile.TemporaryDirectory() as d:
        if ck(k,t,d,0): return s,collections.Counter({'元を断る':1}),bad
        m=t.index('fn f('); e=t.index('fn main')
        ps=[x.end() for x in re.finditer(r'(?:if \([^{}]*\)|else) \{ ',t) if m<x.start()<e]
        for p in ps:
            u=t[:p]+Z+t[p:]; c['腕']+=1
            if ck(k,u,d,0): continue
            c['来ないとした腕']+=1; r=ck(k,u,d,1); c[f'動かした答え {r}']+=1
            if r!=0: bad.append((s,p,r))
    return s,c,bad
if __name__=='__main__':
    k,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); al=len(sys.argv)>4; c=collections.Counter()
    with ProcessPoolExecutor(4) as ex:
        for s,x,bad in ex.map(go,[(k,s,al) for s in range(a,b)],chunksize=8):
            c+=x
            for y in bad: print('!!!',*y,flush=True)
    print(k,a,b,'alias' if al else '',dict(c))
