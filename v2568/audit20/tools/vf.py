import json,subprocess,re,sys
from pathlib import Path
A=Path('/home/user/aud'); W='/mnt/project-files/v2568-20/work'; key=json.load(open(W+'/key.json')); EV='/home/user/ev-lutf40/v2568'
sys.path.insert(0,W)
def strip(t):  # remove comments (incl. ACSL)
    t=re.sub(r'/\*.*?\*/','',t,flags=re.S); t=re.sub(r'//.*','',t); return [l.rstrip() for l in t.splitlines() if l.strip()]
def ann(t): return [l for c in re.findall(r'/\*@.*?\*/|//@[^\n]*',t,flags=re.S) for l in c.splitlines() if l.strip()]
import difflib
def d(a,b):
    x=[l for l in difflib.unified_diff(a,b,n=0,lineterm='') if not l.startswith(('---','+++','@@'))]; return f"+{sum(l[0]=='+' for l in x)}-{sum(l[0]=='-' for l in x)}"
for s in ('formal1','formal2'):
    L=[json.loads(l) for l in open(A/'log'/f'{s}.jsonl')]
    pr=[e for e in L if any('prove' in str(c) for c in e.get('cmd',[]))]
    print(s,'prove-all',len(pr),'runs',round(sum(e['sec'] for e in pr)),'s; all entries',len(L))
    for q,x in key[s].items():
        f=A/s/'fixed'/q/'shelf.c'; t=f.read_text(); o=(A/s/q/'shelf.c').read_text(); base=(A/s/'base/shelf.c').read_text()
        h=subprocess.run(['python3','/home/user/a20/gate20.py',f'fixed/{q}/shelf.c',x[0],'--hidden'],cwd=A/s,capture_output=True,text=True).stdout.strip().replace('\n',' | ')[-90:]
        m=[(e['rc'],e['cmd'][-1].split('/')[-1],[l for l in e['text'].splitlines() if 'OPEN' in l]) for e in pr if e.get('src')==t]
        print(q,x,'code',d(strip(o),strip(t)),'ann vs base',d(ann(base),ann(t)),'|',h,'| proof',m,'admit',len(re.findall(r'\badmit\b|\bassumes?\b|axiom',''.join(ann(base)))),len(re.findall(r'\badmit\b|axiom','\n'.join(ann(t)))))
