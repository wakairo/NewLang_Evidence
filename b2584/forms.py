"""forms.py BASE NEW [PUBLIC.jsonl...]: every .nl of both clones, and public programs.
NEW gives the verdict and the text of BASE, the JSON form has the same verdict and the same
refusals as the text, and each fix with an edit is applied: the refusal must be gone."""
import subprocess,sys,hashlib,os,json,re,collections,time
from concurrent.futures import ThreadPoolExecutor
A,B=sys.argv[1:3]; J='--diagnostic-format=json'; S='--errors=some'; every=int(os.environ.get('EVERY','1'))
seen={}
for r in ('/home/user/NewLang_Compiler','/home/user/NewLang_Evidence'):
    for d,ds,fs in os.walk(r):
        ds[:]=[x for x in ds if x!='.git']
        for f in fs:
            if f.endswith('.nl'):
                t=open(os.path.join(d,f),'rb').read(); seen.setdefault(hashlib.sha1(t).digest(),t)
for f in sys.argv[3:]:
    for i,l in enumerate(open(f)):
        d=json.loads(l)
        if 'source' in d and i%every==0: t=d['source'].encode(); seen.setdefault(hashlib.sha1(t).digest(),t)
PLACE=re.compile(r'^/dev/stdin:(\d+):(\d+)-\d+:\d+: error\([a-z]+\)\[([^]]+)\]',re.M)
def run(c,t,*f):
    try: q=subprocess.run([c,'--check',*f,'/dev/stdin'],input=t,capture_output=True,timeout=300)
    except subprocess.TimeoutExpired: return ('T',b'','')
    return q.returncode,q.stdout,q.stderr.decode(errors='replace')
def records(t,*f):
    r,o,e=run(B,t,J,*f); return r,o,[json.loads(l) for l in e.splitlines()]
def edited(t,edits,at):
    for e in sorted(edits,key=lambda e:e['replace']['start']['byte'],reverse=True):
        a,b=(e['replace'][k]['byte'] for k in('start','end')); new=e['with'].encode(); t=t[:a]+new+t[b:]
        if b<=at: at+=len(new)-(b-a)
    return t,at
def one(t):
    out=[]; n=collections.Counter()
    def bad(k,*x): n['BAD '+k]+=1; out.append((k,t.decode(errors='replace')[:1500],x))
    a=run(A,t); b=run(B,t); n['programs']+=1; n['accepted']+=a[0]==0
    if a!=b: bad('text',a,b)
    r,o,js=records(t)
    if (r,o)!=(a[0],a[1]) or js[0]['record']!='start' or js[-1].get('status')!=r: bad('verdict json',a,r,js)
    if a[0]!=3: return n,out
    s=run(B,t,S); r2,o2,j2=records(t,S)
    if (s[0],r2)!=(3,3) or not s[2].startswith(a[2]): bad('verdict some',a,s)
    p=[(int(l),int(c),k) for l,c,k in PLACE.findall(s[2])]
    q=[(x['place']['start']['line'],x['place']['start']['column'],x['code']) for x in j2 if x['record']=='refusal']
    n['findings']+=len(q); end=j2[-1]['search']; n['search '+end]+=1
    if p!=q and end!='time' and 'too long' not in s[2]: bad('places',p,q)
    for x in j2:
        if x['record']=='checked': n['checked, '+('enough' if x['enough'] else 'instead' if x['instead'] else 'not enough')]+=1
    # the edits: only of refusals that assume nothing, in the source as it is
    by={x['number']:x for x in j2 if x['record']=='refusal'}; ok={x['refusal']:x for x in j2 if x['record']=='checked'}
    for x in j2:
        if x['record']!='advice': continue
        f=by[x['refusal']]
        for k in (f['place'],x['operation'] or f['place']):
            if t[k['start']['byte']:k['end']['byte']].decode(errors='replace')!=k['text']: bad('bytes',k)
        if f['number']!=1: continue
        for fix in x['fixes']+([ok[1]['instead']] if 1 in ok and ok[1]['instead'] else []):
            name=fix['kind']+' '+fix['certainty']
            if not fix['edits']: n[name+', words only']+=1; continue
            t2,at=edited(t,fix['edits'],f['place']['start']['byte']); g=records(t2); first=next((y for y in g[2] if y['record']=='refusal'),None)
            same=first and first['code']==f['code'] and first['place']['start']['byte']==at
            said=ok.get(1,{}).get('enough')
            n[f'{name}, '+('STILL REFUSED' if same else 'gone')+(f', checked {said}' if fix['kind']=='assert' and fix is not (ok.get(1) or {}).get('instead') else '')]+=1
            if same and said is not False: out.append(('still',t.decode(errors='replace')[:3000],fix['text'],f['code']))
    return n,out
T=collections.Counter(); O=[]
with ThreadPoolExecutor(4) as ex:
    for i,(n,o) in enumerate(ex.map(one,seen.values())):
        T.update(n); O+=o
        if i%2000==1999: print(i+1,file=sys.stderr,flush=True)
for k in sorted(T): print(f'{T[k]:7} {k}')
json.dump(O,open('/tmp/forms.json','w'),ensure_ascii=False,default=str)
