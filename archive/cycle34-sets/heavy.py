"""heavy.py OLD NEW SETS CORPUS: the programs that want much memory (limits/words and the versions of test D), which whole.py leaves out. Prints counts only: the versions of test D are private. About 6 minutes."""
import sys,os,collections; V=sys.argv[1:3]; W=sys.argv[3:5]; sys.argv=['whole.py','none']
src=open('whole.py').read().split("if sys.argv[1]=='run'")[0]
import pathlib; g={'__file__':os.path.abspath('whole.py'),'__name__':'h'}; exec(compile(src,'whole.py','exec'),g)
import resource; resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
from concurrent.futures import ThreadPoolExecutor
R=[r for r in g['F'].rows(*W) if r[0].startswith(('drafts','limits/words'))]; print(len(R),flush=True)
with ThreadPoolExecutor(2) as x:
    fs={v:[x.submit(g['one'],(f'{v}',r)) for r in R] for v in V}
    T={v:[f.result().rstrip('\n').split('\t') for f in l] for v,l in fs.items()}
for v,l in T.items(): print(v,'accepted',sum(t[10]=='0' for t in l),'seconds',round(sum(float(t[7]) for t in l)),'MB',max(float(t[8]) for t in l))
A,B=T[V[0]],T[V[1]]; print('verdict differs',sum(a[10]!=b[10] for a,b in zip(A,B)),'code or line differs',sum(a[5:7]!=b[5:7] for a,b in zip(A,B)),'over 1.2x and 1 s',[(a[7],b[7]) for a,b in zip(A,B) if float(b[7])>1 and float(b[7])>1.2*float(a[7])],'memory over 1.2x',sum(float(b[8])>1.2*float(a[8]) and float(b[8])>256 for a,b in zip(A,B)))
