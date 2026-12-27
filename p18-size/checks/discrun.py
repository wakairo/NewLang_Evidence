import json,glob,os,subprocess,sys,collections
P,N=int(sys.argv[1]),int(sys.argv[2]); c=collections.Counter(); ex={}
def src():
    k=0
    for f in sorted(glob.glob('/tmp/p18/src/tests/**/*.nl',recursive=True))+glob.glob('/home/user/w/p2567/scale/*.nl')+['/tmp/p18/sheet2.nl']:
        k+=1
        if k%N==P and 'c400' not in f: yield f,open(f,errors='replace').read()
    for f in sorted(glob.glob('/home/user/w/p2567/pub/*.jsonl')):
        for i,l in enumerate(open(f)):
            k+=1
            if k%N==P:
                d=json.loads(l)
                if 'source' in d: yield f'{os.path.basename(f)}:{i}',d['source']
for name,t in src():
    e=subprocess.run(['/tmp/p18/nl_d','--check','/dev/stdin'],input=t,capture_output=True,text=True).stderr
    for l in {x for x in e.splitlines() if x.startswith('DISC')}:
        c[l]+=1
        if len(ex.setdefault(l,[]))<3: ex[l].append(name)
json.dump([dict(c),ex],open(f'/tmp/p18/disc{P}.json','w')); print('done')
