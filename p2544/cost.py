"""time.py COMPILER: check time of the forms and errors of tests/p2544 and of random programs, one at a time; the least of 3.
Random programs are measured with their eight calls and with an empty main."""
import subprocess,sys,runpy,time,itertools
T="/home/user/NewLang_Compiler/tests/p2544/"
F=runpy.run_path(T+"forms.py"); E=runpy.run_path(T+"errors.py")["ERRORS"]; cc=sys.argv[1]
S=[("form","-".join(c),F["program"](*c)) for c in F["CELLS"]]+[(k,n,"".join(e[i])) for n,e in E.items() for i,k in((0,"near-right"),(1,"wrong"))]
sys.argv=["f",cc,"0","0"]; import fuzz
for brk in (0,1):
    for sd in range(20001,20101):
        prog,r=fuzz.build(sd)
        if brk and not fuzz.damage(prog,r): continue
        S.append(("random-broken" if brk else "random",str(sd),fuzz.text(prog,[(c,None) for c in itertools.product((True,False),repeat=3)])))
S+=[(g+"-definitions",n,s[:s.index("fn main(")]+"fn main() -> unit { unit }\n") for g,n,s in S if g.startswith("random")]
R={}
for g,n,s in S:
    open("tt.nl","w").write(s); b=9
    for _ in range(3):
        t=time.perf_counter(); q=subprocess.run([cc,"--check","tt.nl"],capture_output=True); b=min(b,time.perf_counter()-t)
    R.setdefault(("accepted" if q.returncode==0 else "refused", g.replace("-broken","").replace("near-right","small").replace("wrong","small").replace("form","small") if "defin" not in g else "definitions"),[]).append((b*1000,n))
for k,v in sorted(R.items()):
    v.sort(); p=lambda q:v[min(len(v)-1,int(len(v)*q))][0]
    print(*k,"n",len(v),"median %.1f p95 %.1f p99 %.1f max %.1f ms"%(p(.5),p(.95),p(.99),v[-1][0]),v[-1][1])
