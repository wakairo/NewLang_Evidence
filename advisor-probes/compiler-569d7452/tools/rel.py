import subprocess,re,collections,json,sys
from concurrent.futures import ThreadPoolExecutor
if len(sys.argv)>1: R=[(f,f) for f in sys.argv[1:]]
else:
    ix=[l.rstrip('\n').split('\t') for l in open('/tmp/w/in.idx')]
    R=[(f'/tmp/w/in/{h}.nl',n) for h,n in ix if 'r-originals:' in n and re.search(r'/?(good|changed|programs|originals|orig)/',n.split(':')[1]) and '/bad' not in n]
def one(a):
    f,n=a
    try: p=subprocess.run(['/tmp/b-meas/newlangc','--check',f],capture_output=True,text=True,errors='replace',timeout=60)
    except subprocess.TimeoutExpired: return n,'TO',[]
    return n,p.returncode,re.findall(r'^PROBE (\S+) (\S+) (\S+)$',p.stderr,re.M)
with ThreadPoolExecutor(4) as ex: O=list(ex.map(one,R))
json.dump(O,open('/tmp/w/rel.json','w'))
ok=[o for o in O if o[1]==0]; nb=[o for o in ok if any(x[1]=='needs-body' for x in o[2])]
print('inputs',len(R),'accepted',len(ok),'no body',len(ok)-len(nb))
for n,rc,d in nb: print(n.split(':')[-1],[(x[0],x[2]) for x in d if x[1]=='needs-body'])
