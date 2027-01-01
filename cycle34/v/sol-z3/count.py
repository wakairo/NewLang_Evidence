import re,sys,subprocess,json,pathlib,types
src=open('candidate.nl').read(); code=open('evidence/lemmas.py').read()
anch=[];calls={}
def run(cmd,**k):
    calls[cur].append(k['input']); return types.SimpleNamespace(returncode=0,stdout='unsat',stderr='')
subprocess.run=run
import io,contextlib
for cur in ('G1','G2','G3','G4'):
    calls[cur]=[]; sys.argv=['x',cur]
    c=code.replace("    assert all(x in src for x in anchor.split('\\n'))","    ANCH.append(anchor); assert all(x in src for x in anchor.split('\\n'))")
    with contextlib.redirect_stdout(io.StringIO()): exec(c,{'ANCH':anch})
allg=[q for v in calls.values() for q in v]
L=[l for a in anch for l in a.split('\n')]
lines=[l.strip() for l in src.split('\n') if l.strip() and not l.strip().startswith('//')]
hit=[l for l in lines if any(a.strip() and a.strip() in l for a in L)]
print({k:len(v) for k,v in calls.items()},len(allg),'anchors',len(anch),'fragments',len(L),'source lines',len(lines),'lines touched',len(hit), 'whole',sum(l in [a.strip() for a in L] for l in lines))
fn=re.findall(r'fn (\w+)',src);print('functions',len(fn))
json.dump(L,open('/dev/null','w'))
