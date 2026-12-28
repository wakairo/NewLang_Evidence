import sys,re,subprocess,os,shutil
which=[int(x) for x in sys.argv[2].split(',')]; W='/tmp/mu'+sys.argv[1]
src=open('/tmp/mutc.py').read().replace("S0=os.environ['SRC']","S0=''")
i=src.index('# 段Cで字が変わった所'); j=src.index('\n',src.index('}\n',src.index('FIX={')))
g={}; exec(src[:j+1],g); M=g['M']; FIX=g.get('FIX',{})
for n in which:
    name,f,a,b=M[n]
    if name in FIX: a,b=FIX[name][-2:]
    p=f'{W}/{f}'; s=open(p).read()
    if s.count(a)<1: print(n,name,'NO MATCH',FIX.get(name)); continue
    open(p,'w').write(s.replace(a,b,1))
    m=subprocess.run(f'make -j2 newlangc 2>&1 | grep -E " error" | head -3',shell=True,cwd=W+'/b',capture_output=True,text=True).stdout
    r=subprocess.run([sys.executable,'/home/user/w/wt_c20/tests/p2596/effects.py',W+'/b/newlangc'],capture_output=True,text=True)
    print(n,name,m,r.returncode,re.findall(r'^(\w+: .*?): exit',r.stdout,re.M)[:4],len(re.findall(r'and not refused',r.stdout)),flush=True)
    open(p,'w').write(s)
