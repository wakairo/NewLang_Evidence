import json,glob,os,subprocess,sys,re,collections
P=int(sys.argv[1]); k=0; c=collections.Counter(); o=open(f'resc.{P}','w')
def srcs():
    for f in sorted(glob.glob('/home/user/w/p2567/pub/*.jsonl')):
        for i,l in enumerate(open(f)):
            d=json.loads(l)
            if 'source' in d: yield f'{os.path.basename(f)}:{i}',d['source']
    for f in sorted(glob.glob('/tmp/p20/m/tests/**/*.nl',recursive=True)): yield f[12:],open(f,errors='replace').read()
R=re.compile(r'D (\S+) (\w+) (\w+)( paths)? ok=(\d) (\S*) ?walks=(\d+) answered=(\d+) ([\d.]+)s')
for n,s in srcs():
    k+=1
    if k%4!=P: continue
    r=subprocess.run(['./ib/newlangc','--check','/dev/stdin'],input=s.encode(),capture_output=True); c['programs']+=1; seen={}
    for l in r.stderr.decode(errors='replace').splitlines():
        m=R.match(l)
        if not m: continue
        mode=m[2]+' '+m[3]+(m[4] or ''); t=float(m[9]); c[mode+(' ok' if m[5]=='1' else ' refused')]+=1; c['ms '+mode+(' ok' if m[5]=='1' else ' refused')]+=int(t*1000)
        h=seen.setdefault(m[1],[]); h.append((mode,m[5]))
        if m[5]=='1' and len(h)>1: c['rescued by '+mode+' after '+h[0][0]]+=1; o.write(f'{n} {m[1]} {h}\n')
o.write('END '+json.dumps(c)+'\n')
