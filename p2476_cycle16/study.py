import subprocess,os,collections,re
from rw import rewrite
T='/home/user/NewLang_Compiler/';C='/home/user/w/x_p16c/newlangc'
fs=subprocess.run("git grep -l LiveTail -- '*.nl'",shell=True,capture_output=True,text=True,cwd=T).stdout.split()
os.makedirs('rw',exist_ok=True)
def run(f,sup,*a):
    r=subprocess.run([C,*a,f],capture_output=True,text=True,errors='replace',env={'NLSUP':sup,'NLROUTE':'1'})
    m=re.search(r'error\(\w+\)\[([^]]+)\]: (.*)',r.stderr); return r.returncode,m[1] if m else '-',(re.findall(r'ROUTE (\w+) ok',r.stderr) or ['-'])[0]
K=collections.Counter();out=open('study.tsv','w')
for f in fs:
    t=open(T+f,errors='replace').read();r=rewrite(t);p='rw/'+f.replace('/','__')
    if not r: r=t
    open(p,'w').write(r)
    o=run(T+f,'0');n0=run(p,'0');n=run(p,'30');k=run(p,'30','--check')
    out.write('\t'.join(map(str,(f,*o,*n0,*n,*k[:2])))+'\n');K[o[:2],n[:2],k[:2],n0[2]]+=1
for k,v in K.most_common(): print(v,*k)
