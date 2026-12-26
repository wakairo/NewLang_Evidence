import json,re
from collections import defaultdict,Counter
def load(o,d): return {e['id']:e for e in json.load(open(o+'/manifest.json'))},{r['id']:r for r in json.load(open(d+'/raw.json'))}
def v(e,r):
    if r['check']['rc']!=0: return 'CHECK'
    if e['run']=='check': return 'ok'
    if r['emit']['rc']!=0: return 'C17'
    for a in('cc_','run_'):
        if any(r[a+m]['rc']!=0 for m in('O0','O2','O3','SAN')): return a
    return 'ok'
def undef(e,o): return bool(re.search(r'\bm\d+\((?!\d)|\bu32\(both',open(o+'/'+e['file']).read()))
S={}
for tag,o,a,b in(('v1','orig','main-run','cand-run'),('v2','v2/orig','main-run2','cand-run2')):
    M,x=load(o,a); _,y=load(o,b); c=Counter(); print('=====',tag)
    for i,e in M.items():
        p,q=v(e,x[i]),v(e,y[i]); u=undef(e,o); S[i]=(p,q,u,e)
        if i[0]!='K': c[i[0],e['expect'],'undef' if u else 'defined','main '+p,'cand '+q]+=1
        er=y[i]['check']['err'].strip().split('\n')[0].replace('/home/user/trackR/','')[:210]
        if e['expect']=='reject': print(i,'want',e['line'],'ACCEPTED' if q!='CHECK' else er)
        elif q!='ok' or (p=='ok')>(q=='ok') or u and q=='ok': print(i,p,'->',q,'UNDEF' if u else '',er,'REGRESSION' if p=='ok' and q!='ok' else '')
    for k,n in sorted(c.items()): print(k,n)
for lab,flt in(('v1 all',lambda f:f not in('dj2','u2')),('v1 minus unrelated',lambda f:f not in('dj','u','dj2','u2')),('v2 replacing',lambda f:f not in('dj','u'))):
    for w in(0,1):
        g=defaultdict(dict)
        for i,s in S.items():
            f=i.split('-')[-1]
            if i[0]=='A' and s[3]['expect']=='accept' and flt(f): g[s[3]['group']][f]=s[w]
        print(lab,['main','cand'][w],'all-ok',[k for k,z in g.items() if set(z.values())=={'ok'}],'split',{k:[f for f in z if z[f]!='ok'] for k,z in g.items() if len(set(z.values()))>1},'none',[k for k,z in g.items() if 'ok' not in z.values()])
