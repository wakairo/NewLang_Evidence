"""told.py NEWLANGC [OLD] DIR...: how far summaries carry the calls (--audit-summaries, #2596), for the accepted programs of each DIR (**/*.nl; a name with (private) stays out).
Counted for definitions: told by summaries alone; a body opened (saved by the body); and for programs: refused; result 5 or an entry in `wrong` = a summary that says too much. The reasons for opening follow. With OLD also what was accepted before and is not now."""
import sys,os,json,pathlib,subprocess,collections
from concurrent.futures import ThreadPoolExecutor
def one(j):
    c,f=j
    try: p=subprocess.run([c,'--audit-summaries',str(f)],capture_output=True,text=True,timeout=120)
    except subprocess.TimeoutExpired: return f,'time',{}
    l=[x for x in p.stdout.split('\n') if x.startswith('{"calls"')]; return f,p.returncode,json.loads(l[-1]) if l else {}
def ask(c,F): return [*ThreadPoolExecutor(4).map(one,[(c,f) for f in F])]
if __name__=='__main__':
    A=sys.argv[1:]; B=[a for a in A if os.path.isfile(a)]; print('| set | version | programs | accepted | definitions without calls | told by summaries alone | body opened | wrong summary |\n'+'| --- '*8+'|'); T=[]
    for d in [a for a in A if os.path.isdir(a)]:
        F=sorted(pathlib.Path(d).rglob('*.nl')); got={}
        for c in B:
            R=ask(c,F); D=collections.Counter(); W=collections.Counter(); bad=0
            for f,r,s in R:
                bad+=r==5 or bool(s.get('wrong'))
                if r==0: D.update(s.get('decided',{})); W.update(s.get('opened_definitions',{}))
            got[c]={f for f,r,_ in R if r==0}; print(f'| {d} | {os.path.basename(c)} | {len(F)} | {len(got[c])} |',D.pop('no calls',0),'|',D.pop('summaries',D.pop('summary',0)),'|',D.pop('bodies',0),'|',bad,'|',dict(D) or ''); T.append((d,os.path.basename(c),W.most_common(8)))
        if len(B)>1: print('LOST',len(l:=got[B[1]]-got[B[0]]),[str(x) for x in sorted(l)[:5]])
    for t in T: print(*t)
