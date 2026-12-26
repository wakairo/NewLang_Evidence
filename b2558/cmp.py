import json,re,collections
q=lambda v,p:sorted(v)[min(len(v)-1,int(p*len(v)))]
r=[json.loads(l) for l in open('/tmp/w/all.jsonl')]
H=2.3179e9
def carries(s):
    return bool(re.search(r'(sum \w+ \{[^}]*HeapArray|Option<HeapArray|sum \w+ \{[^}]*\b(Pair|Duo|Box\w*)\b)',s)) 
own=[x for x in r if x['set']=='cycle14-sets' and x['ok'] and 'HeapArray' in x['src']]
sums=[x for x in own if re.search(r'^sum ',x['src'],re.M)]
non=[x for x in r if x['ok'] and x['set']!='cycle14-sets' and 1700<=x['size']<=3100]
heap=[x for x in non if 'HeapArray' in x['src']]; plain=[x for x in non if 'HeapArray' not in x['src']]
opt=[x for x in own if x not in sums]
def mains(x): 
    m=x['src'].split('fn main(')[-1]; return len(re.findall(r'\bf\(',m))
for n,g in (('own with user sum',sums),('own without',opt),('other, HeapArray',heap),('other, none',plain)):
    f=lambda k:q([k(x) for x in g],.5)
    print(n,len(g),'ms %.0f p95 %.0f'%(1e3*f(lambda x:x['total'])/H,1e3*q([x['total'] for x in g],.95)/H),'bytes',f(lambda x:x['size']),'calls',f(mains),'bodies',f(lambda x:x['bodies']),'clones',f(lambda x:x['clones']),'cloneMB %.1f'%(f(lambda x:x['clone_bytes'])/1e6),'seals',f(lambda x:x['seals']),'sealMB %.1f'%(f(lambda x:x['seal_bytes'])/1e6),'syntaxMB %.1f'%(f(lambda x:x['source_bytes'])/1e6),'compareMB %.1f'%(f(lambda x:x['compare_bytes'])/1e6),'clone%% %.0f seal%% %.0f inquiry%% %.0f'%tuple(100*f(lambda x,k=k:x[k]/x['total']) for k in('clone_ticks','seal_ticks','inquiry_ticks')),'nodes',f(lambda x:x['nodes']),'defbodies',f(lambda x:x['definition_bodies']))
