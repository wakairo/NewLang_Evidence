import subprocess,time,glob,os
B,N='/tmp/w/newlangc.base','/tmp/w/n4/newlangc'
fs=[p for p in subprocess.run("grep -rlE '\\bloop *\\(' /home/user/NewLang_Compiler/tests --include=*.nl",shell=True,capture_output=True,text=True).stdout.split()]
def t(b,f):
    m=9
    for _ in range(3):
        s=time.perf_counter(); r=subprocess.run([b,'--check',f],capture_output=True); m=min(m,time.perf_counter()-s)
    return m,r.returncode
a=n=0;k=0
for f in fs:
    x,y=t(B,f),t(N,f)
    if x[1]==y[1]==0: a+=x[0];n+=y[0];k+=1
print(k,a,n,n/a)
