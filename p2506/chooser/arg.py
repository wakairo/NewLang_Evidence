import sys,re,subprocess,os
sys.path.insert(0,'/home/user/NewLang_Compiler/tests/p2476'); 
from helper_choice import *
from concurrent.futures import ThreadPoolExecutor
D=f"fn drop1(x: OneBacking) -> unit {{ {release('x')} unit }}\nfn drop2(n: usize, x: OneBacking) -> unit {{ {release('x')} unit }}\nfn drop3(x: OneBacking, n: usize) -> unit {{ {release('x')} unit }}\nfn idd(x: OneBacking) -> OneBacking {{ x }}\nfn nn(k: bool) -> usize {{ if (k) {{ usize(1) }} else {{ usize(2) }} }}\nstruct Hold {{ m: usize, n: usize }}\nfn num(x: OneBacking) -> usize {{ {release('x')} usize(3) }}\nfn may(x: OneBacking) -> Option<usize> {{ {release('x')} Option<usize>::Some(usize(3)) }}\n"
C="choose(keep, first, second)"
OPT="match {} {{ None => {{ unit }}, Some(got) => {{ let OneBacking {{ allocation, raw }} = got; deallocate(allocation, raw); unit }}, }};"
F={
'first':f"drop1({C});", 'first-of-two':f"drop3({C}, usize(1));", 'first-then-if':f"drop3({C}, if (keep) {{ usize(1) }} else {{ usize(2) }});",
'second':f"drop2(usize(1), {C});", 'second-if':f"drop2(if (keep) {{ usize(1) }} else {{ usize(2) }}, {C});",'second-call':f"drop2(nn(keep), {C});",
'nested':f"drop1(idd({C}));", 'nested2':f"drop1(idd(idd({C})));",'nested-second':f"drop2(usize(1), idd({C}));",
'struct':f"let h = Hold {{ m: num({C}), n: usize(1) }};",'struct-last':f"let h = Hold {{ m: usize(1), n: num({C}) }};",
'struct-if':f"let h = Hold {{ m: num({C}), n: if (keep) {{ usize(1) }} else {{ usize(2) }} }};",
'match-num':f"match may({C}) {{ None => {{ unit }}, Some(n) => {{ unit }}, }};",
'if-num':f"if (num({C}) < usize(4)) {{ unit }} else {{ unit }};",'sum':f"let z = usize(1) + num({C});",
'match':OPT.format(f"Option<OneBacking>::Some({C})"), 'match-id':OPT.format(f"Option<OneBacking>::Some(idd({C}))"),
'outer-return':"let picked = outer(keep, first, second); "+PICKED, 'outer-arg':"drop1(outer(keep, first, second));", 'outer-id':"let picked = outid(keep, first, second); "+PICKED,
'if-arg':f"drop1(if (keep) {{ {SECOND} first }} else {{ {FIRST} second }});",
'destructure':f"let OneBacking {{ allocation, raw }} = {C}; deallocate(allocation, raw);",
}
O=f"fn outer{PARAMETERS} {{ return {C}; }}\nfn outid{PARAMETERS} {{ return idd({C}); }}\n"
def prog(k,extra=""):
    CHOICES['x']=(BOTH+D+(O if 'out' in k else ''),F[k]+extra)
    return program('x',(True,False),end="")
if __name__=="__main__":
    os.makedirs('/home/user/w/arg/o',exist_ok=True)
    V={'ok':'','dbl-first':again('first'),'dbl-second':again('second')}
    jobs=[]
    for k in F:
        for v,e in V.items():
            p=f'/home/user/w/arg/o/{k}.{v}.nl'; open(p,'w').write(prog(k,e)); jobs.append((k,v,p))
        for r,(x,y) in {'leak-raw':("deallocate(allocation, raw); unit }\nfn drop2","unit }\nfn drop2")}.items(): pass
    def one(c,p):
        out=[]
        for o in (['--check'],[]):
            r=subprocess.run([c,*o,p],capture_output=True,text=True,env={**os.environ,'ASAN_OPTIONS':'detect_leaks=0'})
            m=re.search(r'AddressSanitizer: (\S+)|runtime error',r.stderr); q=re.search(r'\[([A-Z][A-Z0-9-]+)\]',r.stderr)
            out.append('ASAN' if m else f"{r.returncode}{' '+q[1] if q else ''}")
        return out[0] if out[0]==out[1] else '/'.join(out)
    cs=sys.argv[1:]
    with ThreadPoolExecutor(4) as ex:
        res=list(ex.map(lambda j:[one(c,j[2]) for c in cs],jobs))
    for j,r in zip(jobs,res): print(f"{j[0]:15}{j[1]:11}",' | '.join(r))
