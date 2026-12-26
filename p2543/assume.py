import subprocess,collections,sys
T='/home/user/NewLang_Compiler/'
F=[T+f for f in subprocess.run(['git','-C',T,'ls-files','*.nl'],capture_output=True,text=True).stdout.split()]
c=collections.Counter();ex={}
import re
def v(b,f):
    r=subprocess.run([b,'--contracts=assume',f],capture_output=True);m=re.search(rb'\[([\w-]+)\]: ([^\n]*)',r.stderr);return 'ok' if r.returncode==0 else (m and (m[1]+b' '+m[2][:60]).decode())
for f in F:
    k=(v(sys.argv[1],f),v(sys.argv[2],f))
    if k[0]!=k[1] or 'contracts' in str(k): c[k]+=1;ex.setdefault(k,f)
for k in c:print(c[k],k,ex[k])
