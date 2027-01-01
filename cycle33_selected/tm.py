import os,subprocess,time,sys
fs=[l.strip() for l in open('corpus.txt')]
def run(c,f):
    if os.path.exists('/tmp/tm.c'): os.remove('/tmp/tm.c')
    t=time.time(); p=subprocess.Popen([c,'--emit-c17-to','/tmp/tm.c',f],stdout=-3,stderr=-3); _,s,r=os.wait4(p.pid,0); p.returncode=0
    return r.ru_utime+r.ru_stime,r.ru_maxrss/1024
T=[0,0]; rows=[]
for f in fs:
    a=run('build/main/newlangc',f); b=run('build/cand/newlangc',f); T[0]+=a[0]; T[1]+=b[0]; rows.append((f,a,b))
print('total',T,T[1]/T[0])
for f,a,b in rows:
    if max(a[0],b[0])>=1 or max(a[1],b[1])>=100: 
        if b[0]>1.15*a[0] or b[1]>1.1*a[1]: print('again',f,a,b,*[(run('build/main/newlangc',f)[0],run('build/cand/newlangc',f)[0]) for _ in range(2)])
big=[(f,a,b) for f,a,b in rows if max(a[0],b[0])>=1]; print(len(big),'over 1 s, worst',max((b[0]/a[0] for f,a,b in big),default=0)); m=[(f,a,b) for f,a,b in rows if max(a[1],b[1])>=100]; print(len(m),'over 100 MB, worst',max((b[1]/a[1] for f,a,b in m),default=0))
