import sys,importlib,pathlib,random
sys.path[:0]=['/tmp/t/archive/cycle35-sets','/tmp/t/archive/cycle34-sets']
out=pathlib.Path('/tmp/g')
for m,n in(('lenmix',4000),('index',4000)):
    src=open([p+'/'+m+'.py' for p in sys.path[:2] if pathlib.Path(p+'/'+m+'.py').exists()][0]).read()
    # only the definitions
    lines=[];
    for l in src.split('\n'):
        if l.startswith(('NEW','if __name__','a=','A=','args','N=','run')): break
        lines.append(l)
    g={'__name__':'x'}
    try: exec('\n'.join(lines),g)
    except Exception as e: print(m,'cut',e)
    d=out/m; d.mkdir(exist_ok=True)
    for s in range(1,n+1):
        t=g['make'](s); t=t if isinstance(t,str) else t[0]; (d/f'{s}.nl').write_text(t)
    print(m,len(t))
sys.argv=['x']; sys.path.insert(0,'/tmp/f/f2665')
import told33
d=out/'told33'; d.mkdir(exist_ok=True)
for i,g in enumerate(told33.L): (d/f'{i}-{"good" if g[2]=="良" else "bad"}.nl').write_text(g[3])
