"""auditsame.py OLD NEW DIR...: --audit-summaries of two versions, for a change of what the audit says only. Usable summaries must say the same; a summary no caller goes by must say that it does not know; the result must be the same."""
import sys,os,json,pathlib,subprocess,collections
from concurrent.futures import ThreadPoolExecutor
def ask(c,f):
    p=subprocess.run([c,'--audit-summaries',str(f)],capture_output=True,text=True); J=[json.loads(l) for l in p.stdout.split('\n') if l.startswith('{')]
    return p.returncode,p.stderr,{j['function']:j for j in J if 'collected' in j},J
def one(f):
    a,b=(ask(c,f) for c in sys.argv[1:3]); C=collections.Counter(); bad=[]
    if a[:2]!=b[:2]: bad.append(('result or text',a[0],b[0]))
    if set(a[2])!=set(b[2]): bad.append(('functions',))
    for n in set(a[2])&set(b[2]):
        x,y=a[2][n],dict(b[2][n]); known=y.pop('relations_known',None)
        if x['collected'] and x['unused'] is None:
            C['usable']+=1
            if x!=y or known is not True: bad.append(('usable differs',n,{k:(x.get(k),y.get(k)) for k in {*x,*y} if x.get(k)!=y.get(k)},known))
        else:
            C['not usable']+=1
            if known is not False or y.get('effects_known') or y.get('effects') or y.get('relations') or y.get('holds')!='unknown' or y.get('returns') is not None: bad.append(('says it knows',n,y))
    for s in(a,b):
        for j in s[3]:
            if j.get('wrong'): C['wrong in '+('old' if s is a else 'new')]+=1
    rest=lambda J:[{k:v for k,v in j.items() if k not in('confirmed','compared')} for j in J if 'collected' not in j]
    if rest(a[3])!=rest(b[3]): C['other lines differ']+=1; bad.append(('lines',next(((p,q) for p,q in zip(rest(a[3]),rest(b[3])) if p!=q),None)))
    return f,C,bad
for d in sys.argv[3:]:
    T=collections.Counter(); K=collections.Counter(); E={}
    for f,C,bad in ThreadPoolExecutor(3).map(one,sorted(pathlib.Path(d).rglob('*.nl'))):
        T.update(C); T['programs']+=1
        for b in bad: K[b[0]]+=1; E.setdefault(b[0],(str(f),str(b)[:500]))
    print(d,dict(T),'BAD',dict(K)); [print('  ',*v) for v in E.values()]
