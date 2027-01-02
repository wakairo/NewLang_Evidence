import os,sys,subprocess,re; KS=os.environ['KS']; BB=sys.argv[1:]; sys.argv=['x','a']
src=open('/home/user/c36/wordb/long.py').read().split("for k in(sys.argv")[0]; exec(src)
for k in KS.split(','):
  for m in(100,):
    f='/tmp/mm3.nl'; open(f,'w').write(prog(k,m)); r=[]
    for b in BB:
        e=subprocess.run(['valgrind','--tool=callgrind','--callgrind-out-file=/tmp/cg6.out',b,'--check',f],capture_output=True,text=True).stderr
        z=re.search(r'Collected : (\d+)',e); r.append(int(z.group(1))//1000000 if z else e[-300:])
    print(k,m,r,flush=True)
