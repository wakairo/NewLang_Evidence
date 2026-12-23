import sys,subprocess,random,copy; sys.path.insert(0,'/home/user/NewLang_Compiler/tests/p2455'); sys.dont_write_bytecode=True
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
import forms as m, programs
def sites(st,p=()):
    for i,s in enumerate(st):
        yield p+(i,)
        for j,x in enumerate(s):
            if isinstance(x,list) and j and not(s[0]=='grant' and j==2) and s[0]!='exit':
                yield from sites(x,p+(i,j))
def broken(st):
    for f in (lambda r:False,*(f for _,_,f in programs.failures(40))):
        try: m.simulate(st,f)
        except programs.Broken: return True
        except KeyError: return True
    return False
def job(k):
    r=random.Random(k); st=copy.deepcopy(m.Generator(k%4000).steps)
    if len(m.Source(st,seed=k).text)>6000: return 'skip',k,''
    S=[p for p in sites(st)]
    def lst(p):
        L=st
        for a,b in zip(p[:-1:2],p[1:-1:2]): L=L[a][b]
        return L
    F=[p for p in S if lst(p)[p[-1]][0]=='free']
    if not F: return 'skip',k,''
    p=r.choice(F); L=lst(p); i=p[-1]; how=r.choice(('drop','dup','order','use'))
    if how=='drop': L.pop(i)
    elif how=='dup': L.insert(i,L[i])
    elif how=='use':
        if L[i][1][0]!='node': return 'skip',k,''
        L.insert(i+1,('read',L[i][1]))
    else:
        j=r.randrange(len(L)); L[i],L[j]=L[j],L[i]
    b=broken(st); f=f'/tmp/w/neg/{k}.nl'; open(f,'w').write(m.Source(st,seed=k).text)
    q=subprocess.run(['/tmp/fe/newlangc','--check',f],capture_output=True,text=True)
    c=q.stderr.split('[')[1].split(']')[0] if '[' in q.stderr else 'OK'
    return ('UNSOUND' if b and c=='OK' else 'valid-rejected' if not b and c!='OK' else 'broken' if b else 'valid'),k,how+' '+c
import os; os.makedirs('/tmp/w/neg',exist_ok=True)
C=Counter()
with ThreadPoolExecutor(2) as e:
    for a,k,c in e.map(job,range(int(sys.argv[1]),int(sys.argv[2]))):
        C[a,c]+=1
        if a in('UNSOUND','valid-rejected'): print(a,k,c)
for x in sorted(C.items(),key=str): print(x)
