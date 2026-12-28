"""pairarg.py の正しいプログラムの生成Cを324組の入力で動かし、Pythonの値と比べる。python3 pairrun.py newlangc 本数 種 作業フォルダ"""
import sys,subprocess,pathlib,re
sys.path.insert(0,str(pathlib.Path(__file__).parent)); import pairarg as P
from concurrent.futures import ThreadPoolExecutor
def ev(t,n,m):
    e=t.split('probe(n: usize, m: usize) -> usize { ')[1].split(' }\n')[0]
    env={'n':n,'m':m,'usize':int,**{k:P.two[k] for k in P.two},**P.one}
    for q in re.findall(r'let (\w+) = (.*?); ',e): env[q[0]]=eval(q[1],env)
    return eval(re.sub(r'let \w+ = .*?; ','',e).replace('/','//'),env)
def one(s):
    b,t=P.make(s)
    if b or 'export(c) fn probe' not in t: return 'skip'
    d=pathlib.Path(f'{sys.argv[4]}/{s}'); d.mkdir(exist_ok=True); (d/'a.nl').write_text(t); o=subprocess.run([sys.argv[1],'--emit-c-library',d/'a',d/'a.nl'],capture_output=True,text=True)
    if o.returncode: return '断る'
    K=[(n,m) for n in P.K for m in P.K]
    (d/'d.c').write_text('#include <stdio.h>\n#include <stddef.h>\nextern size_t probe(size_t,size_t);\nint main(void){static const size_t k[][2]={'+','.join('{%dull,%dull}'%x for x in K)+'};for(size_t i=0;i<sizeof k/sizeof*k;++i)printf("%zu\\n",probe(k[i][0],k[i][1]));return 0;}\n')
    g=subprocess.run(f'gcc-14 -std=c17 -O1 -fsanitize=undefined,address -c a.c -o a.o && gcc-14 -fsanitize=undefined,address a.o d.c -o a && ./a',shell=True,cwd=d,capture_output=True,text=True)
    if g.returncode or 'runtime error' in g.stderr: return 'Cの異常'
    r=list(map(int,g.stdout.split())); w=[ev(t,*x) for x in K]; subprocess.run(['rm','-r',d])
    return '値が合う' if r==w else f'値が違う {s}'
import collections; c=collections.Counter()
with ThreadPoolExecutor(3) as x: c.update(x.map(one,range(int(sys.argv[3]),int(sys.argv[3])+int(sys.argv[2]))))
print(c)
