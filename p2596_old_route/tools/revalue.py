"""take the values of every kept program anew from the old way, and compare with the new"""
import sys,re,subprocess,tempfile,os,collections,concurrent.futures as F
sys.path.insert(0,'/tmp/w/o1/tests/p2596'); import kept
T=kept.written(); D=tempfile.mkdtemp(dir='/dev/shm')
def values(b,f,k):
    q=subprocess.run([b,f],capture_output=True)
    if q.returncode: return 'c%d'%q.returncode,[]
    open(k+'.c','w').write(kept.watched(q.stdout.decode()))
    g=subprocess.run(['gcc-14','-std=c17','-O0','-Wall','-Werror','-o',k,k+'.c'],capture_output=True,text=True)
    if g.returncode: return 'cc'+g.stderr[:300],[]
    r=subprocess.run([k],capture_output=True,timeout=20); os.unlink(k); os.unlink(k+'.c')
    return str(r.returncode),[v for v in map(int,re.findall(rb'^=(\d+)$',r.stderr,re.M)) if not 2**40<=v<2**48]
def one(x):
    i,l=x; c=l.split('\t'); f='tests/'+c[0]
    if c[0] in T: f=f'{D}/{i}.nl'; open(f,'wb').write(T[c[0]].encode('latin-1'))
    if c[3][0]=='c' : return l,'noC'
    a,b=values('/tmp/o/base',f,f'{D}/a{i}'),values(sys.argv[1],f,f'{D}/b{i}')
    k='same' if a==b else 'more' if a[0]==b[0] and kept.inside(a[1],b[1]) else 'DIFF'
    if k=='DIFF': print(c[0],str(a)[:300],str(b)[:300])
    was=c[4]; c[4]=' '.join(map(str,a[1])); 
    if a[0]!=c[3]: k+='-exit'; print(c[0],a[0],c[3])
    return '\t'.join(c),k
os.chdir('/tmp/w/o1')
L=open('tests/p2596/kept.tsv').read().splitlines()
if len(sys.argv)>2: L=L[::int(sys.argv[2])]
with F.ThreadPoolExecutor(4) as p: O=list(p.map(one,enumerate(L)))
print(collections.Counter(k for _,k in O))
if len(sys.argv)==2: open('/tmp/o/kept.new','w').write('\n'.join(l for l,_ in O)+'\n')
