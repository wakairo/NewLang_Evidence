import subprocess,sys,collections,glob
N=sys.argv[1]; d=sys.argv[2]
o=subprocess.run(['python3','/tmp/w/run.py',N,'j',*sorted(glob.glob(d+'/*.nl'))],capture_output=True,text=True).stdout
r=collections.OrderedDict()
for l in o.splitlines():
    n=l.split()[0]; b,f=n.rsplit('-',1)
    s='native' if 'run=0 0 0' in l else ('RUN '+l[34:].split('run=')[1][:60] if 'c17=0' in l else ('C17' if 'check=0' in l else l.split('[')[-1].split(']')[0]))
    if s not in('native','C17') and 'RUN' not in s and l.count('[')==0: s=l[35:200]
    r.setdefault(b,{})[f]=s
for b,x in r.items():
    v=set(x.values()); print(f"{b:22}", ('same  '+v.pop()) if len(v)==1 else 'DIFF  '+str(x))
