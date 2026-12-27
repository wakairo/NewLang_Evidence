"""miss.py NEWLANGC: which later diagnostics of corpus-a.json (v2585) an earlier run did not name."""
import sys; sys.path.insert(0,'/tmp/v/v2585')
import json,replay as R,collections
d=json.load(open('/tmp/v/v2585/corpus-a.json'))
for r in d:
    sn=r['snaps']; back=R.steps([s['src'] for s in sn]); said=[R.run(sys.argv[1],s['src']) if not s['ok'] else {'diags':[]} for s in sn]
    print('==',r['name'],[len(s['diags']) for s in said])
    for j,s in enumerate(sn):
        if s['ok']: continue
        old=R.diags(s['was'])
        if not old: continue
        line,code=old[0]; l,i=line,j; first=None
        while i and l in back[i]:
            l,i=back[i][l],i-1; first=(i,l)
        if first and first[0]<j and j:
            i,l=first
            ok=l in {x[0] for x in said[i]['diags']}
            if not ok: print(j,code,'first at',i,'line',l,'|',sn[i]['src'].splitlines()[l-1].strip()[:90],'| said',said[i]['diags'][-3:])
