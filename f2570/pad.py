# 上限を上げた版で、関係の無い関数を前か後ろに足して判定とCの動きが変わらないかを見る（#2567 ア）
#   python3 pad.py newlangc 足す関数の数 置き場 [本数]
import sys,os,re,subprocess,tempfile,collections,random
from concurrent.futures import ThreadPoolExecutor
N,K,P=sys.argv[1],int(sys.argv[2]),sys.argv[3]; F=sorted(f for f in os.listdir(P) if f.endswith('.nl')); random.Random(7).shuffle(F); F=F[:int(sys.argv[4])] if len(sys.argv)>4 else F
PAD=''.join(f'fn zz_pad{i}(a: u32, b: bool) -> u32 {{ let c = if (b) {{ u32({i}) }} else {{ a }}; if (c < u32(9)) {{ c + u32(1) }} else {{ {"zz_pad%d(c, b)"%(i-1) if i%8 else "c"} }} }}\n' for i in range(K))
def go(t):
    with tempfile.TemporaryDirectory() as d:
        open(d+'/a.nl','w').write(t); q=subprocess.run([N,'--check',d+'/a.nl'],capture_output=True,text=True,timeout=300); m=re.search(r'\[([\w-]+)\]',q.stderr); r=[q.returncode,m and m[1]]
        if q.returncode==0 and 'extern(c' not in t and 'export(c' not in t:
            e=subprocess.run([N,'--emit-c17-to',d+'/a.c',d+'/a.nl'],capture_output=True); r.append(e.returncode)
            if not e.returncode:
                g=subprocess.run(['gcc-14','-w','-std=c17','-O0',d+'/a.c','-o',d+'/x'],capture_output=True); r.append(g.returncode)
                if not g.returncode:
                    try: r.append(subprocess.run([d+'/x'],capture_output=True,timeout=10).returncode)
                    except subprocess.TimeoutExpired: r.append('T')
        return r
def one(f):
    t=open(P+'/'+f,errors='replace').read(); return f,go(t),go(PAD+t),go(t+'\n'+PAD)
C=collections.Counter(); X=collections.defaultdict(list)
with ThreadPoolExecutor(4) as ex:
    for f,a,b,c in ex.map(one,F):
        C[str(a[0])+('' if a==b==c else ' 違う')]+=1
        if not a==b==c: X[str((a,b,c))].append(f)
print(C)
for k,v in sorted(X.items(),key=lambda z:-len(z[1]))[:12]: print(len(v),k,v[:2])
