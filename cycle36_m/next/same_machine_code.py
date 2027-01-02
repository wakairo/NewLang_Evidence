import sys,subprocess,tempfile,os
sys.argv=['x','/tmp/b9/newlangc.main','/tmp/b9/newlangc','/tmp/w9','/tmp/p']
exec(open('/tmp/p/cdiff.py').read())
def o(v,f):
    c=g(v,f)[1]; d=tempfile.mkdtemp(); open(d+'/a.c','wb').write(c)
    p=subprocess.run(['gcc-14','-std=c17','-O2','-S','-o','-','a.c'],cwd=d,capture_output=True); subprocess.run(['rm','-rf',d]); return p.returncode,p.stdout
L=[r[0] for r in R if not r[3]]
def t2(f): x,y=o(a,f),o(b,f); return f,x[0],x==y,g(a,f)[2]==g(b,f)[2]
Z=list(ThreadPoolExecutor(4).map(t2,L)); print(len(Z),'翻訳失敗',sum(z[1]!=0 for z in Z),'機械語が同じ',sum(z[2] for z in Z),'文が同じ',sum(z[3] for z in Z))
