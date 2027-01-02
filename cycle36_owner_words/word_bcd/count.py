"""行8-2を重ねた版（stk）で、呼ばれるのに要約が使えない関数を、要る語で分ける。usage: count.py [show LABEL]"""
import subprocess,json,sys,collections,pickle,re,os
from concurrent.futures import ThreadPoolExecutor
S='/home/user/build/stk/newlangc'; F='/home/user/build/fate2/newlangc'; N='/home/user/build/snb/newlangc'
def label(ex,why):
    """(語, くわしく)。ex は break でない出口の集合"""
    if why not in('takes another owner or link','returns another owner or link','takes a LifetimeDomain'): return 'ほか',why
    if not ex: return 'ほか','出口なし'
    one=[]
    for own,res in ex:
        own=dict(o.rsplit(':',1) for o in own.split()); r=[t for t in res.split() if not t.startswith('*')]
        v=tuple(t for t in r if t.endswith('!')); p=[t.split('=',1) for t in r if '=' in t]
        summ=any('?' in a for a,_ in p) or bool(v)
        new=[b for _,b in p if b.startswith('NEW')]; kept=[b for _,b in p if not b.startswith('NEW') and b not in('UNKNOWN','ONE-OF')]
        unk=[b for _,b in p if b in('UNKNOWN','ONE-OF')]
        link=any(t.startswith('*') and ('NEW' in t or 'UNKNOWN' in t or 'ONE-OF' in t) for t in res.split())
        one.append((v,tuple(sorted(r)),frozenset(k for k,x in own.items() if x=='ended'),summ,bool(new),bool(kept),bool(unk),link,tuple(sorted(new))))
    same=len({(o[1],o[2]) for o in one})==1; o=one[0]
    d=('直和' if any(x[3] for x in one) else '')+(' 出口が違う' if not same else '')+(' ptr不明' if any(x[6] for x in one) else '')+(' link' if any(x[7] for x in one) else '')
    det=d+' '+'/'.join(sorted({','.join(x[8]) for x in one}))[:150]
    if any(x[3] for x in one) or not same: return 'D',det
    if o[6]: return 'D',det
    if o[4] and o[5]: return 'B',det
    if o[4]: return 'C',det
    return 'A?',det
def one(f):
    k='T' if '/rest/t/' in f else 'repo'
    ok=subprocess.run([N,'--check',f],capture_output=True)
    t='/tmp/fate.'+re.sub(r'\W','_',f)
    if os.path.exists(t): os.remove(t)
    subprocess.run([F,'--check',f],capture_output=True,env=dict(os.environ,FATE=t)); ex=collections.defaultdict(set)
    if os.path.exists(t):
        for l in open(t,errors='replace'):
            a=l.rstrip('\n').split('\t')
            if a[1]!='break': ex[a[0]].add((a[2].strip(),a[3].strip()))
        os.remove(t)
    o=subprocess.run([S,'--audit-summaries',f],capture_output=True).stdout.decode('utf8','replace'); fn={};called=set()
    for x in o.splitlines():
        try:d=json.loads(x)
        except Exception: continue
        if 'collected' in d: fn[d['function']]=d
        if 'call' in d: called.add(d['call'])
    need={}
    for n in called:
        s=fn.get(n)
        if s is None: need[n]=('ほか','記録なし')
        elif s['unused'] and not s['shown']: need[n]=label(ex.get(n,set()),s['unused'])+(s.get('owners_unknown'),)
    return k,f,ok.returncode==0,ok.stderr.decode('utf8','replace').split('\n')[0][-110:],need
if __name__=='__main__':
    fs=[l.split()[0] for l in open('/home/user/wa/W.txt') if l.strip()]
    with ThreadPoolExecutor(4) as e: R=list(e.map(one,fs))
    pickle.dump(R,open('/tmp/count.pkl','wb'))
    for g in('T','repo'):
        r=[x for x in R if x[0]==g]; print('##',g,len(r),'今 通る',sum(x[2] for x in r))
        c=collections.Counter(' '.join(sorted({v[0] for v in x[4].values()})) or '(なし)' for x in r if not x[2])
        for a,n in c.most_common(): print('  ',n,a)
        dd=collections.Counter(v[:2] for x in r if not x[2] for v in x[4].values())
        for a,n in dd.most_common(45): print('      ',n,*a)
