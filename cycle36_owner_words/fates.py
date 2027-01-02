"""fates.py: what becomes of each owner at each exit of the functions whose calls need their bodies (#2596, cycle 36).
It needs the compiler of measure.patch, and rest-LIST.tsv with its programs (track-t-memo, archive/cycle36-sets). The paths are those of one machine."""
import csv,os,subprocess,collections,re,json
L=list(csv.DictReader(open('/mnt/project-files/track-t-right1539/rest-LIST.tsv'),delimiter='\t',quoting=csv.QUOTE_NONE))
idx={}
for r,_,fs in os.walk('/root/rest'):
    for f in fs: idx[os.path.relpath(os.path.join(r,f),'/root/rest')]=os.path.join(r,f)
def find(p):
    for k,v in idx.items():
        if k==p or k.endswith('/'+p) : return v
W=[x for x in L if re.search('owner|link|LifetimeD|takes a ptr',x['words'])]
from concurrent.futures import ThreadPoolExecutor
def run(x):
    f=find(x['program']); t='/tmp/fx/'+x['sha256'][:12]+x['callee']
    os.makedirs('/tmp/fx',exist_ok=True)
    if os.path.exists(t): os.remove(t)
    subprocess.run(['/home/user/build/fate/newlangc','--check',f],env={**os.environ,'FATE':t,'NOSHAPE':os.environ.get('NOSHAPE','0')},capture_output=True)
    fn=collections.defaultdict(set)
    if os.path.exists(t):
        for l in open(t):
            a=l.rstrip('\n').split('\t'); fn[a[0]].add((a[1],a[2].strip(),a[3].strip()))
    au=subprocess.run(['/home/user/build/fate/newlangc','--audit-summaries',f],capture_output=True,text=True).stdout
    defs={}
    for l in au.splitlines():
        try:j=json.loads(l)
        except: continue
        if 'function' in j: defs[j['function']]=j
    return x,fn,defs
def label(ex,d):
    labs=set()
    for kind,own,res in ex:
        own=dict(o.rsplit(':',1) for o in own.split()) if own else {}
        r=[t for t in res.split() if '=' in t]; v=[t[:-1] for t in res.split() if t.endswith('!')]
        L=set()
        top=[t for t in r if not t.startswith('*')]
        link=[t for t in r if t.startswith('*')]
        new={t.split('=')[1][4] for t in top if '=NEW' in t}; kept=[t for t in top if '=NEW' not in t and 'UNKNOWN' not in t and 'ONE-OF' not in t]
        if 'ended' in own.values(): L.add('end')
        if kept and not new:
            L.add('keep-whole' if all(re.sub(r'^r','',t.split('=')[0])==re.sub(r'^[^.?]+','',t.split('=')[1]) for t in kept) else 'keep-moved')
        if kept and new: L.add('new-on-received('+''.join(sorted(new))+')')
        if new and not kept: L.add('new('+''.join(sorted(new))+')')
        if any('UNKNOWN' in t or 'ONE-OF' in t for t in top): L.add('ptr-choice')
        if link: L.add('link:'+('new' if all('=NEW' in t for t in link) else 'named' if not any('UNKNOWN' in t for t in link) else 'unknown'))
        labs.add((' '.join(sorted(L)) or '-', frozenset(t.split('=')[1] for t in kept), frozenset(k for k,x in own.items() if x=='ended'), ','.join(v)))
    a={l[0] for l in labs}; 
    if not ex: return 'NO-EXIT-SEEN'
    diff=len(labs)>1
    byv=diff and len({l[3] for l in labs})==len(labs)
    return ' / '.join(sorted(a))+(' [by variant]' if byv else ' [differs by exit]' if diff else '')
if __name__=='__main__':
    R=[*ThreadPoolExecutor(8).map(run,W)]
    C=collections.Counter(); ex={}; un=collections.Counter(); need=[]
    for x,fn,defs in R:
        src='repo' if x['program'].startswith('repo') else 'T'
        l=label(fn.get(x['callee'],set()),None); C[src,l]+=1; ex.setdefault((src,l),x['program']+':'+x['callee'])
        ns=set()
        for n,d in defs.items():
            if d.get('unused') and n!='main':
                ns.add(label(fn.get(n,set()),None))
                for a in d['assumed']:
                    if a.startswith('no name'): un[src,a]+=1; ns.add('PREMISE '+a)
        need.append((src,frozenset(ns)))
    for (s,l),n in sorted(C.items(),key=lambda z:(z[0][0],-z[1])): print(f'{n:4} {s:4} {l:60} {ex[s,l]}')
    print('unnamed premises'); [print(n,*k) for k,n in un.most_common(20)]
    print('need sets'); [print(n,s,sorted(k)) for (s,k),n in collections.Counter(need).most_common(60)]
    print('CUMULATIVE')
    norm=lambda k:k.replace(' [by variant]',' [d]').replace(' [differs by exit]',' [d]')
    stages=[('A hand back unchanged, or end everything (every exit alike)',{'-','keep-whole','end','end keep-whole','keep-moved'}),
     ('B + new root and Domain on the received backing',{'new-on-received(dp)'}),
     ('C + all new, one shape',{'new(adp)','end new(adp)'}),
     ('D + exits that differ','[d]')]
    have=set()
    for n,s in stages:
        if s!='[d]': have|=s
        ok=lambda k: (all((y in have) for y in re.sub(r' \[.*','',k).split(' / ')) and ('[' not in k or s=='[d]' or set(re.sub(r' \[.*','',k).split(' / '))<={'-'}))
        print(n,collections.Counter(src for src,k in need if all(ok(z) for z in k)))
    print('left',[ (s,sorted(k)) for s,k in need if not all(ok(z) for z in k)][:40])
