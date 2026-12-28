"""counts.py COMPILER SETS CORPUS OUT.tsv [GROUP,GROUP]: the numbers of a build that ends with a line `COUNTS name=number ...` (#2615, point 4; the build is made
with the patches of cycle21_stage_c, branch claude/project-thread-e26tky). By group, and for accepted and refused programs apart, the sums.
bodies_opened of two versions can only be compared on programs that both take, because a refusal ends the count."""
import sys,subprocess,re,collections; from concurrent.futures import ThreadPoolExecutor
import five
c,s,k,out=sys.argv[1:5]; G=sys.argv[5].split(',') if len(sys.argv)>5 else None; P=[r for r in five.rows(s,k) if not G or r[0] in G]
def one(r):
    try: q=subprocess.run([c,'--check',str(r[4])],capture_output=True,text=True,errors='replace',preexec_fn=five.lim)
    except Exception as e: return r,'-',{}
    m=re.search(r'^COUNTS (.*)$',q.stderr,re.M); return r,'ok' if q.returncode==0 else 'no',{a:int(b) for a,b in (x.split('=') for x in m[1].split())} if m else {}
with ThreadPoolExecutor(3) as x: R=list(x.map(one,P))
T=collections.OrderedDict(); N=collections.Counter()
for r,v,d in R:
    for g in(r[0],'all'): T.setdefault((g,v),collections.Counter()).update(d); N[g,v]+=1
open(out,'w').write(''.join('\t'.join([r[0],r[1],v,*(f'{a}={b}' for a,b in d.items())])+'\n' for r,v,d in R))
for (g,v),d in T.items(): print(g,v,N[g,v],' '.join(f'{a}={b}' for a,b in d.items() if b))
