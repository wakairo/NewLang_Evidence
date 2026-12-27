import subprocess,sys,re
for f in sys.argv[1:]:
    d=subprocess.run(['git','diff','-U0','--',f],capture_output=True,text=True).stdout
    kill=set();n=0
    for l in d.split('\n'):
        m=re.match(r'@@ -\S+ \+(\d+)',l)
        if m:n=int(m[1]);continue
        if l.startswith('+++'):continue
        if l.startswith('+'):
            if l=='+':kill.add(n)
            n+=1
    L=open(f).read().split('\n')
    open(f,'w').write('\n'.join(x for i,x in enumerate(L,1) if i not in kill))
