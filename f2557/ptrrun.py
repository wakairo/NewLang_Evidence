"""ptrelem.py が書き出した、通った物の生成CをASanとUBSanで動かす。 python3 ptrrun.py newlangc フォルダ"""
import sys,glob,re,subprocess,tempfile,collections
from concurrent.futures import ThreadPoolExecutor
K,D=sys.argv[1:3]
def go(p):
    s=open(p).read().replace('fn top(','export(c) fn top(').replace('fn main() -> unit { unit }\n','')
    h,t=s.split('export(c) fn top(')
    s=h+'export(c) fn top('+re.sub(r'\b([wso]): span',r'nonnull \1: span',t)
    ps=[x.split(':')[0].strip() for x in re.split(r',\s*(?=\w+:)',re.search(r'fn top\((.*?)\) ->',h+'fn top('+t).group(1))]
    with tempfile.TemporaryDirectory() as d:
        open(d+'/a.nl','w').write(s)
        e=subprocess.run([K,'--emit-c-library',d+'/lib',d+'/a.nl'],capture_output=True,text=True)
        if e.returncode: return p,'公開すると断る '+e.stderr.split('\n')[0][-160:]
        a=','.join({'w':'w,3','s':'s,2','o':'o,2','i':'i','k':'k'}[x] for x in ps)
        open(d+'/m.c','w').write('#include "lib.h"\n#include <stdlib.h>\n#include <stdint.h>\nint main(void){for(size_t i=0;i<5;++i)for(size_t k=0;k<4;++k){size_t*w=calloc(3,8),*o=calloc(2,8);uint8_t*s=calloc(2,1);(void)o;(void)w;(void)s;top(%s);free(w);free(o);free(s);}return 0;}\n'%a)
        q=subprocess.run(f'gcc-14 -fsanitize=address,undefined -fno-sanitize-recover=all -w -std=c17 -O1 {d}/m.c {d}/lib.c -o {d}/x && {d}/x',shell=True,capture_output=True,text=True)
        return p,'異常0' if not q.returncode else '異常 '+q.stderr[:300]
with ThreadPoolExecutor(4) as x: R=list(x.map(go,sorted(glob.glob(D+'/*.nl'))))
print(dict(collections.Counter(r for _,r in R)))
