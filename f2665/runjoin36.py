"""joinlocal36.py の受理された本を、Cまで作ってASan・UBSanつきで4通り動かす。usage: runjoin36.py 基準 候補 間隔（新しく通った物だけ）"""
import sys,subprocess,tempfile,collections,joinlocal36 as t
from concurrent.futures import ThreadPoolExecutor
A,B,n=sys.argv[1],sys.argv[2],int(sys.argv[3])
def one(c):
    s=t.text(c).encode(); r=lambda K:subprocess.run([K,'--check','/dev/stdin'],input=s,capture_output=True).returncode
    if r(B) or not r(A): return None
    with tempfile.TemporaryDirectory() as d:
        open(d+'/a.nl','wb').write(s); q=subprocess.run([B,'--emit-c-library',d+'/o',d+'/a.nl'],capture_output=True,text=True)
        if q.returncode: return 'Cを作れない '+q.stderr[:160]
        import glob,os
        cs=glob.glob(d+'/o/**/*.c',recursive=True) or glob.glob(d+'/o*.c')+([d+'/o'] if os.path.isfile(d+'/o') else [])
        open(d+'/m.c','w').write('#include <stdbool.h>\n#include <stdint.h>\nuint8_t go(bool,bool);int main(void){for(int i=0;i<4;i++)if(go(i&1,i>>1)!=1&&go(i&1,i>>1)>4)return 9;return 0;}')
        q=subprocess.run(['gcc-14','-w','-fsanitize=address,undefined','-fno-sanitize-recover','-fsanitize-address-use-after-scope','-I',d+'/o','-o',d+'/x',d+'/m.c','-x','c',*cs],capture_output=True,text=True)
        if q.returncode: return 'Cが組めない '+q.stderr[:200]
        q=subprocess.run([d+'/x'],capture_output=True,text=True); return '動いた' if q.returncode==0 else '!!! '+q.stderr[:200]
with ThreadPoolExecutor(4) as e: print(collections.Counter(e.map(one,t.L[::n])).most_common(8))
