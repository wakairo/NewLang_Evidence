import subprocess,os
fs=open('/home/user/corpusT.txt').read().split()+open('/home/user/corpus36.txt').read().split(); R=[]
def run(b,f):
    if os.path.exists('/tmp/q9.c'): os.remove('/tmp/q9.c')
    p=subprocess.Popen([b,'--emit-c17-to','/tmp/q9.c',f],stdout=-3,stderr=-3);_,s,r=os.wait4(p.pid,0);p.returncode=0; return r.ru_maxrss/1024,r.ru_utime+r.ru_stime
for f in fs: R.append((f,run('build/a0',f),run('build/worda/newlangc',f)))
m=sorted(R,key=lambda x:-x[2][0]/x[1][0])
print(len(R),'1.25倍超',sum(x[2][0]>1.25*x[1][0] for x in R),'0.8倍未満',sum(x[2][0]<.8*x[1][0] for x in R),'合計',sum(x[2][0] for x in R)/sum(x[1][0] for x in R))
for x in m[:14]: print(x[0][-34:],*[round(v,2) for v in x[1]+x[2]])
