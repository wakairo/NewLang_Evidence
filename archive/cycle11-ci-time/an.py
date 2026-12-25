import re,glob,json,collections
S=['51684272341','51706873014','51715643361','51727194391']; N=dict(zip(S,('5c5ecc33','5aaca263','dde9e8ea','077e340f')))
T={}; INFO={}
for f in sorted(glob.glob('logs/*.log')):
    r,j=re.match(r'logs/(\d+)-(.*)\.log',f).groups(); t=open(f,errors='replace').read()
    cpu=re.search(r'"cpu": "([^"]+)"',t); tot=re.search(r'Total Test time \(real\) =\s*([\d.]+)',t)
    d={m[1]:float(m[2]) for m in re.finditer(r'Test\s+#\d+: (\S+) \.*\s*Passed\s+([\d.]+) sec',t)}
    T[r,j]=d; INFO[r,j]=(cpu[1].replace(' Processor','') if cpu else '?',float(tot[1]) if tot else 0,len(d),round(sum(d.values())))
for j in sorted({j for _,j in T}):
    print(j,*[f"{N[r]}: {INFO[r,j][0][:22]} wall {INFO[r,j][1]:.0f} n {INFO[r,j][2]} sum {INFO[r,j][3]}" for r in S],sep='\n   ')
json.dump([[k[0],k[1],v,INFO[k]] for k,v in T.items()],open('t.json','w'))
