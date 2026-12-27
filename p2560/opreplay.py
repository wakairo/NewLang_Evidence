# V's replay after the language grew: a round only counts if the new compiler still refuses its line
import json,sys,pathlib,collections
sys.path.insert(0,'v/v2585'); import replay as R
B=pathlib.Path(sys.argv[1]).resolve(); c=collections.Counter(); left=[]
for r in json.load(open('v/v2585/corpus-a.json')):
    s=[R.run(B,x['src']) for x in r['snaps']]
    for j,(x,y) in enumerate(zip(r['snaps'],s)):
        if x['ok']: continue
        c['old refusals']+=1
        if y['ok']: c['now accepted']+=1; continue
        old=R.diags(x['was']) if isinstance(x['was'],str) else x['was']
        l=old[0][0] if old else None; now={d[0] for d in y['diags']}
        c['its line is now fine' if l not in now else 'its line is still refused']+=1
        # was this line, unchanged, there and silent in the round before?
        if l in now and j:
            t=x['src'].splitlines()[l-1]; p=r['snaps'][j-1]['src'].splitlines()
            if t in p:
                told=any(p[d[0]-1]==t for d in s[j-1]['diags'] if d[0] and d[0]<=len(p))
                c['  same text a round earlier: '+('told' if told else 'NOT told')]+=1
                if not told: left.append((r['name'],j,l,old[0][1],[d[1] for d in y['diags'] if d[0]==l],t.strip()))
for k,v in c.items(): print(k,v)
for x in left: print(x)
