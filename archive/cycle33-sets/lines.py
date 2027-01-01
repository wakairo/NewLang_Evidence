"""lines.py OLD NEW OLD.tsv NEW.tsv SETS CORPUS: the time and memory lines of #2665 from two outputs of ../cycle21-sets/five.py measure. What is over a line is timed again, alone, three times each.
lines.py public COMPILER FOLDER: the 114 published programs through --check and the C."""
import sys,pathlib,subprocess,re
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'cycle21-sets')); import five
from concurrent.futures import ThreadPoolExecutor
if sys.argv[1]=='public':
    c,D=sys.argv[2],sorted(pathlib.Path(sys.argv[3]).rglob('*.nl')); out='/tmp/lines-public'; pathlib.Path(out).mkdir(exist_ok=True)
    def one(p):
        lib='export(c)' in p.read_text(); r=[]
        for a in(['--check',str(p)],['--emit-c-library',f'{out}/{p.stem}',str(p)] if lib else ['--emit-c17-to',f'{out}/{p.stem}.c',str(p)]):
            x=subprocess.run([c,*a],capture_output=True,text=True); r.append('ok' if x.returncode==0 else (re.search(r'\[([A-Z0-9-]+)\]',x.stderr+x.stdout) or [0,f'exit {x.returncode}'])[1])
        return p.stem,*r
    with ThreadPoolExecutor(4) as x: R=list(x.map(one,D))
    print(len(R),'both pass:',sum(r[1:]==('ok','ok') for r in R)); [print('  ',*r) for r in R if r[1:]!=('ok','ok')]; sys.exit()
old,new,fo,fn,S,C=sys.argv[1:7]; A,B=five.load(fo),five.load(fn); P={(r[0],r[1]):r[4] for r in five.rows(S,C)}; K=[k for k in A if k in B]
print('programs',len(K),'| seconds',*(f'{sum(R[k][5] for k in K):.0f}' for R in(A,B)),f'x {sum(B[k][5] for k in K)/sum(A[k][5] for k in K):.2f} (line 1.10)','| lost',sum(A[k][2]=='ok'!=B[k][2] for k in K),'| newly taken',sum(B[k][2]=='ok'!=A[k][2] for k in K))
def over(name,i,low,line):
    L=[k for k in K if A[k][i]>=low]; Q=[k for k in L if B[k][i]>line*A[k][i]]; bad=[]
    for k in Q:
        a,b=(min(five.ck(c,P[k])[i-2] for _ in range(3)) for c in(old,new))
        if b>line*a: bad.append((k[0],k[1] if not k[0].startswith('drafts') else '(private)',B[k][2],f'{a:.2f} -> {b:.2f}'))
    print(f'{name}: {len(L)} at {low} or more, over x{line} at first {len(Q)}, again when timed alone {len(bad)}',*bad,sep='\n  ')
over('seconds',5,1,1.5); over('MB',6,100,1.25)
w=[k for k in K if A[k][5]<1<=B[k][5] and B[k][5]>1.5*A[k][5]]; print('under 1 s before, 1 s or more now and over x1.5 (not in the line):',len(w),[(k[0],round(A[k][5],2),round(B[k][5],2)) for k in w[:10]])
