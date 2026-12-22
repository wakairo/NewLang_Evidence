import sys,os,subprocess as s,collections,concurrent.futures as cf
N,D=sys.argv[1:3]; tag='h'+str(os.getpid())
def one(f):
    r=s.run([sys.executable,'/tmp/w/run.py',N,tag,f],capture_output=True,text=True).stdout
    if 'run=0 0 0' in r: return 'native'
    if 'c17=4' in r: return 'C17'
    m=r.find('[')
    return r[m+1:r.find(']')] if m>0 else r[35:80].strip()
fs=sorted(x for x in os.listdir(D) if x.endswith('.nl')); g=collections.OrderedDict()
with cf.ThreadPoolExecutor(6) as ex:
    for f,r in zip(fs,ex.map(lambda f:one(D+'/'+f),fs)):
        k,form=f[:-3].rsplit('-',1); g.setdefault(k,{})[form]=r
c=collections.Counter()
for k,v in g.items():
    st='same' if len(set(v.values()))==1 else 'DIFF'
    c[st,'native' if 'native' in v.values() else 'stops']+=1
    print(f"{k:24}{st:6}"+'  '.join(f"{a}={b}" for a,b in v.items()))
print(dict(c))
