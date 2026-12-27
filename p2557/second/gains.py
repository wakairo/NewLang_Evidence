import json,subprocess,collections,tempfile
from pathlib import Path
c=collections.Counter();D={}
for l in open('/tmp/m/pub11.jsonl'):
    r=json.loads(l)
    if r['exit'] and not r['new_exit']:D.setdefault(r['set'],[]).append(r['n'])
with tempfile.TemporaryDirectory() as t:
    t=Path(t)
    for s,ns in D.items():
        L=open(f'/tmp/m/sets/{s}.jsonl').readlines()
        for n in ns:
            d=json.loads(L[n]);(t/'a.nl').write_text(d['source']);e=subprocess.run(['/tmp/m/new11',t/'a.nl'],capture_output=True,text=True)
            if e.returncode:c[s,d.get('expected'),'noC '+e.stderr.split(': ',1)[1][:90]]+=1;print(d['source'][:1500]) if len(c)<2 else 0;continue
            (t/'a.c').write_text(e.stdout);g=subprocess.run(['clang','-std=c17','-Wall','-Wextra','-Werror','-Wno-unused','-Wno-tautological-compare','-fsanitize=address,undefined','-fno-sanitize-recover=all',t/'a.c','-o',t/'a'],capture_output=True)
            c[s,d.get('expected'),d.get('kind'),'run %s'%subprocess.run([t/'a'],capture_output=True).returncode if not g.returncode else 'cc']+=1
for k in c.items():print(k)
