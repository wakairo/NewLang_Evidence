import sys; src=open('/tmp/q/outl.py').read().split("D=tempfile.mkdtemp")[0]; exec(src)
import tempfile
D=tempfile.mkdtemp(dir='/dev/shm')
T=[u for _,_,u in P]
e=open('/tmp/w/n62/tests/p2557/ending.py').read(); g={}; sys.argv=['x','a','b','none']; exec(e[:e.index('def run(')],g)
T+=[t for _,t in g['RIGHT']]+[t for _,_,t in g['WRONG']]
def one(i):
    p=f'{D}/{i}.nl'; open(p,'w').write(T[i])
    c=subprocess.run([NEW,'--check',p],capture_output=True,text=True).returncode
    a=subprocess.run([NEW,'--audit-summaries',p],capture_output=True,text=True)
    k=set(re.findall(r'"premise[a-z_]*":"?([^",}]*)',a.stdout))
    return c,a.returncode,'SUMMARY-WRONG' in a.stdout+a.stderr, a.stdout if 'zz_' in a.stdout or 'fin' in a.stdout else ''
with ThreadPoolExecutor(4) as x: A=list(x.map(one,range(len(T))))
print(collections.Counter(a[:3] for a in A)); print(A[-23][3][:2500])
subprocess.run(['rm','-r',D])
