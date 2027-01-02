"""表の本を `--emit-c-library` で本当にCにし、検査との食い違いと、Cの字の差を見る。main が空の表は、普通の書き出しでは空のCになるので、こちらを使う。
python3 emitlib36.py 表(afterlink36|owntwin36|ownword36) 間隔 基準 候補…  （RUN=1 なら、良い本を最後の版のCで、ASan・UBSanつきで4通り動かす）"""
import sys,subprocess,collections,importlib,tempfile,os,re
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
T=importlib.import_module(sys.argv[1]); n=int(sys.argv[2]); KS=sys.argv[3:]; X=T.L; text=getattr(T,'prog',None) or T.text
def norm(t): return tuple(sorted(l for l in t.splitlines()))   # 前方宣言の順だけの違いを除く
def one(i):
    s=text(X[i]); o=[]; C=[]; run=''
    with tempfile.TemporaryDirectory() as d:
        open(d+'/a.nl','w').write(s)
        for j,K in enumerate(KS):
            os.mkdir(f'{d}/{j}')
            k=subprocess.run([K,'--check',d+'/a.nl'],capture_output=True).returncode; c=subprocess.run([K,'--emit-c-library',f'{d}/{j}/l',d+'/a.nl'],capture_output=True).returncode
            o+=[k,c]; C.append(re.sub('sha256:[0-9a-f]+','',open(f'{d}/{j}/l.c').read()) if c==0 else '')
        if os.environ.get('RUN') and C[-1] and not T.bad(X[i]):
            f=re.search(r'export\(c\) fn (\w+)\((.*?)\)',s); two=f[2].count(':')==2; j=len(KS)-1
            open(f'{d}/{j}/m.c','w').write(f'#include "l.h"\nint main(void){{ for(int i=0;i<4;++i) (void){f[1]}({"i&1,i>>1" if two else "i&1"}); return 0; }}\n')
            g=subprocess.run(['gcc-14','-w','-O0','-fsanitize=address,undefined','-fno-sanitize-recover','l.c','m.c','-o','x'],cwd=f'{d}/{j}',capture_output=True,text=True)
            run='組めない '+g.stderr[:200] if g.returncode else '動く' if subprocess.run(['./x'],cwd=f'{d}/{j}',capture_output=True).returncode==0 else '!!! 止まる'
    return i,tuple(o),'同じ' if len(set(C))==1 else '行の順だけ違う' if len({norm(c) for c in C})==1 else '違う',len(C[-1])>3000,run
c=collections.Counter(); ex={}
with ThreadPoolExecutor(4) as e:
    for i,*k in e.map(one,range(0,len(X),n)): c[tuple(k)]+=1; ex.setdefault(tuple(k),i)
print('（検査とCの終了コードの並び）, Cの字が同じ, Cが空でない, 実行')
for k,v in c.most_common(): print(v,k,'例',ex[k])
