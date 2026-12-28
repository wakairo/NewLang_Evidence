import re,subprocess,pathlib,concurrent.futures as f,tempfile,collections,sys
C=pathlib.Path('/tmp/t20/C'); A,B=sys.argv[1:3]
P=[p for g in('r18-good','r19-good','recursive','levels','plain8','long3') for p in sorted((C/g).glob('*.nl'))]+sorted((C/'public').glob('*.nl'))[::6]+sorted((C/'mix').glob('*.nl'))[::6]
def e(b,p):
    with tempfile.TemporaryDirectory() as d:
        q=subprocess.run(['/tmp/s19/'+b,'--emit-c-library','lib',str(p)],capture_output=True,cwd=d); 
        if b'EXPORT-NONE' in q.stderr: q=subprocess.run(['/tmp/s19/'+b,'--emit-c17-to','lib.c',str(p)],capture_output=True,cwd=d)
        return q.returncode,[re.sub(rb'_Static_assert\(PTRDIFF_MAX[^\n]*\n',b'',re.sub(rb'sources sha256:\w+',b'',x.read_bytes())) for x in sorted(pathlib.Path(d).glob('*'))],q.stderr[:200]
def one(p): a,b=e(A,p),e(B,p); return p.parent.name,'refused' if a[0] and b[0] else 'same' if a[:2]==b[:2] else 'DIFF '+p.name,a,b
with f.ThreadPoolExecutor(4) as x: R=list(x.map(one,P))
print(collections.Counter((r[0],r[1].split()[0]) for r in R)); D=[r for r in R if 'DIFF' in r[1] and r[2][0]==0]; print('both accepted but C differs',len(D))
for r in D[:3]:
    print(r[0],r[1],r[2][0],r[3][0]); print('\n'.join([f'{u} | {v}' for m,n in zip(r[2][1],r[3][1]) for u,v in zip(m.split(b"\n"),n.split(b"\n")) if u!=v][:5]))
