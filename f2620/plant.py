import sys,os,shutil,subprocess
sys.argv=['x','/tmp/c/v1','/tmp/mu']+sys.argv[1:]
sys.path.insert(0,'/home/user/NewLang_Evidence/f2620'); import mutu as m
d='/tmp/mu/t0'; i=int(sys.argv[3])
n,f,a,b=m.M[i]; a,b=m.FIX.get(n,(a,b))
for g in m.FILES: shutil.copyfile(m.S+'/'+g,d+'/'+g)
s=open(d+'/'+f).read(); assert s.count(a)==1; open(d+'/'+f,'w').write(s.replace(a,b))
subprocess.run(['ninja','-C',d+'/b','newlangc'],check=True,stdout=subprocess.DEVNULL); shutil.copy(d+'/b/newlangc',sys.argv[4]); print(n)
