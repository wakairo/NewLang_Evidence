"""The hole of the first prototype (NLBUG=1): an old link stays behind on the first round only."""
import sys;sys.argv=['x'];sys.path.insert(0,'/tmp/w')
import table,os,subprocess
for name in table.T:
    if '最初の回だけ' not in name:continue
    for n in(5,6,8):
        open('b.nl','w').write(table.text(name,n));r=[]
        for m,b in(('0',0),('1',0),('1',1),('3',0),('3',1)):
            e=dict(os.environ,NLPROTO=m)
            if b:e['NLBUG']='1'
            r.append(f"{m}{'b' if b else ''}:{subprocess.run(['./nl','--check','b.nl'],capture_output=True,env=e).returncode}")
        print(name,n,*r,flush=True)
