import sys,re,subprocess; sys.path.insert(0,'/tmp/o'); from tracev import trace
import glob
have={l.split('\t')[0] for l in open('tests/p2596/kept.tsv')}
F=[f for d in('p930/sources','p1208','p2175','r-trial8-check-if') for f in sorted(glob.glob(f'tests/{d}/**/*.nl',recursive=True)) if f[6:] not in have]
L=open('tests/p2596/kept.tsv').read().splitlines()
for f in F:
    r=[]
    for b in('/tmp/o/base','/tmp/o/s14'):
        q=subprocess.run([b,'--check',f],capture_output=True,text=True); m=re.search(r'\[([A-Z][A-Z0-9-]+)\]',q.stderr); t=trace(b,f); r.append((q.returncode,m and m[1],t[0],t[1]))
    a,n=r; v=[x for x in a[3] if not 2**40<=x<2**48]; it=iter(n[3])
    print(f,a[:3],n[:3],v,'SAME' if a[0]==n[0] and a[2]==n[2] and all(x in it for x in v) else 'DIFF')
    L.append('\t'.join([f[6:],str(n[0]),n[1] or '-',str(n[2]),' '.join(map(str,v))]+(['oom'] if n[2]==0 and n[0]==0 else [])))
open('tests/p2596/kept.tsv','w').write('\n'.join(sorted(L))+'\n')
