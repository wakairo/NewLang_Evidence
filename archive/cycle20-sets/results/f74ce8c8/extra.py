import subprocess,pathlib,sys,re,tempfile,concurrent.futures as f,collections
C=pathlib.Path('/tmp/t20/C'); R=[l.split('\t') for l in open('/tmp/t20/same-b1.tsv').read().splitlines()]
def some(r):
    p=str(C/r[0]/(r[1]+'.nl')); q=[subprocess.run(['/tmp/s19/'+b,'--check','--errors=some',p],capture_output=True) for b in('m7','b1')]; return (q[0].returncode,q[0].stderr)==(q[1].returncode,q[1].stderr)
def c(r):
    t=open(C/r[0]/(r[1]+'.nl')).read()+'\nexport(c) fn go_zz() -> usize { usize(0) }\n'; o=[]
    for b in('m7','b1'):
        with tempfile.TemporaryDirectory() as d:
            (pathlib.Path(d)/'x.nl').write_text(t); (pathlib.Path(d)/'e.h').write_text(''); q=subprocess.run(['/tmp/s19/'+b,'--emit-c-library','lib',*(['--c-header','e.h'] if 'extern(c)' in t else []),'x.nl'],cwd=d,capture_output=True)
            o.append((q.returncode,q.stderr,[re.sub(rb'sources sha256:\w+',b'',x.read_bytes()) for x in sorted(pathlib.Path(d).glob('lib*'))]))
    return o[0]==o[1],o[0][0]
bad=[r for r in R if r[4]!='0']; bad=[r for r in bad if r[0]not in('public','triples','mix')]+[r for r in bad if r[0]in('public','triples','mix')][::4]
no=[r for r in R if r[3]!='0' and r[4]=='0']
with f.ThreadPoolExecutor(4) as x: print('some',len(bad),'differ',list(x.map(some,bad)).count(False)); print('no entry',len(no),collections.Counter(x.map(c,no)))
