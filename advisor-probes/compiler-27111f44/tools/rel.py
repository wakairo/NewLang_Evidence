import subprocess,re,collections,json
from concurrent.futures import ThreadPoolExecutor
ix=[l.rstrip('\n').split('\t') for l in open('/home/user/w/in.idx')]
R=[(h,n) for h,n in ix if 'r-originals:' in n and re.search(r'/?(good|changed|programs|originals)/',n.split(':')[1]) and '/bad' not in n]
def one(a):
    h,n=a
    try: p=subprocess.run(['/home/user/b-meas/newlangc','--check',f'/home/user/w/in/{h}.nl'],capture_output=True,text=True,errors='replace',timeout=40)
    except subprocess.TimeoutExpired: return n,'TO',[],0,False
    return n,p.returncode,re.findall(r'^PROBE (\S+) (\S+) (\S+)$',p.stderr,re.M),len(re.findall(r'^fn ',open(f'/home/user/w/in/{h}.nl',errors='replace').read(),re.M)),'PROBE-SPECIALIZED' in p.stderr
with ThreadPoolExecutor(3) as ex: O=list(ex.map(one,R))
json.dump(O,open('/home/user/w/rel.json','w'))
C=collections.Counter(r[1] for r in O); print(len(R),C)
G=collections.defaultdict(lambda:[0,0,0,0,0,0,0]); codes=collections.Counter()
for n,rc,d,nf,sp in O:
    if rc!=0: continue
    g=G[n.split(':')[0]]; k=collections.Counter(x[1] for x in d); g[0]+=1; g[1]+=sp
    full=len(d)>=nf and not sp; g[2]+=full; g[3]+=full and k['needs-body']==0; g[4]+=k['told']; g[5]+=k['needs-body']; g[6]+=k['leaf']
    codes.update(x[2] for x in d if x[1]=='needs-body')
print('cycle: accepted, specialized, fully measured, told-only programs, defs told, defs need body, leaf')
T=[0]*7
for k,v in sorted(G.items()): print(k,v); T=[a+b for a,b in zip(T,v)]
print(T); print(codes.most_common(15))
