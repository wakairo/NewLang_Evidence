import json,subprocess,collections
from concurrent.futures import ThreadPoolExecutor
ix=dict(l.rstrip('\n').split('\t') for l in open('/tmp/w/in.idx'))
H=[r['h'] for r in map(json.loads,open('/tmp/w/reg.jsonl')) if r['v']=='new' and r['rc'] not in(0,'TO') and 'r-originals' in ix[r['h']]]
def notes(e):
    L=e.split('\n'); i=next((i for i,l in enumerate(L) if 'error(' in l),None); o=[]
    if i is None: return o
    for l in L[i+1:]:
        if 'error(' in l: break
        if 'note:' in l and 'not checked further' not in l: o.append(l)
    return o
def allnotes(e): return any('note:' in l for l in e.split('\n'))
def one(h):
    a,b=[subprocess.run(['/tmp/b-new/newlangc','--check',*x,f'/tmp/w/in/{h}.nl'],capture_output=True,text=True,errors='replace').stderr for x in([],['--errors=some'])]
    return bool(notes(a)),bool(notes(b)),allnotes(b),notes(a)==notes(b)
with ThreadPoolExecutor(4) as ex: O=list(ex.map(one,H))
print(len(O),collections.Counter(O),'default',sum(o[0] for o in O),'some real',sum(o[1] for o in O),'some any',sum(o[2] for o in O))
