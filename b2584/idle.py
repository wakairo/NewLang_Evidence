"""idle.py NEWLANGC: diagnostics at lines that stayed until the program was accepted (v2585)."""
import sys; sys.path.insert(0,'/tmp/v/v2585')
import json,replay as R
d=json.load(open('/tmp/v/v2585/corpus-a.json'))
seen=set()
for r in d:
    sn=r['snaps']
    if not sn[-1]['ok']: continue
    back=R.steps([s['src'] for s in sn]); alive={l:l for l in range(1,len(sn[-1]['src'].splitlines())+1)}
    for j in range(len(sn)-1,-1,-1):
        if not sn[j]['ok']:
            for l,c in R.run(sys.argv[1],sn[j]['src'])['diags']:
                if l in alive.values():
                    t=sn[j]['src'].splitlines(); k=(r['name'],t[l-1],c)
                    print(r['name'],j,l,c,t[l-1].strip()[:110], '' if k not in seen else '(dup)'); seen.add(k)
        alive={z:back[j][l] for z,l in alive.items() if l in back[j]}
