import json,re,sys
from collections import Counter,defaultdict
D=sys.argv[1]; M={e['id']:e for e in json.load(open('orig/manifest.json'))}
R={r['id']:r for r in json.load(open(f'{D}/raw.json'))}
def verdict(e,r):
    if r['check']['rc']!=0: return 'CHECK'
    if e['run']=='check': return 'ok'
    if r['emit']['rc']!=0: return 'C17'
    if any(r['cc_'+m]['rc']!=0 for m in('O0','O2','O3','SAN')): return 'GCC'
    if any(r['run_'+m]['rc']!=0 for m in('O0','O2','O3','SAN')): return 'NATIVE'
    return 'ok'
def span(r):
    m=re.search(r':(\d+):\d+-(\d+):\d+: error',r['check']['err']); return (int(m[1]),int(m[2])) if m else None
form=defaultdict(Counter); grp=defaultdict(dict); T=Counter()
for i,e in M.items():
    if i[0]=='K': continue
    v=verdict(e,R[i])
    if e['expect']=='accept':
        T[i[0],v]+=1
        if i[0]=='A': form[i.split('-')[1]][v]+=1; grp[e['group']][i.split('-')[1]]=v
print(T)
for f,c in form.items(): print(f,dict(c))
sp=[g for g,x in grp.items() if len(set(x.values()))>1]; sp2=[g for g,x in grp.items() if len({v for f,v in x.items() if f not in('u','dj')})>1]
print('split',len(sp),sp,'| without unrelated forms',len(sp2),sp2)
print('all ok groups',[g for g,x in grp.items() if set(x.values())=={'ok'}],'none ok',[g for g,x in grp.items() if 'ok' not in x.values()])
for i,e in M.items():
    if e['expect']=='reject':
        s=span(R[i]); print(i,'accepted!' if R[i]['check']['rc']==0 else re.search(r'\[(.*?)\]',R[i]['check']['err'])[1],s,'want',e['line'],'START' if s and s[0]==e['line'] else 'within' if s and s[0]<=e['line']<=s[1] else 'off')
