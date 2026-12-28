import json,glob,os,subprocess,sys,collections
P=int(sys.argv[1]); k=0; c=collections.Counter(); o=open(f'orc.{P}','w')
def srcs():
    for f in sorted(glob.glob('/home/user/w/p2567/pub/*.jsonl')):
        for i,l in enumerate(open(f)):
            d=json.loads(l)
            if 'source' in d: yield f'{os.path.basename(f)}:{i}',d['source']
    for f in sorted(glob.glob('/tmp/p20/m/tests/**/*.nl',recursive=True)): yield f[12:],open(f,errors='replace').read()
def run(b,s,e={}): r=subprocess.run([f'./{b}/newlangc','--check','/dev/stdin'],input=s.encode(),capture_output=True,env={**os.environ,**e}); return r.returncode,(r.stdout+r.stderr).decode(errors='replace')
for n,s in srcs():
    k+=1
    if k%4!=P: continue
    a=run('c0',s); b=run('nb',s); c['n']+=1
    if b!=a: c['diff']+=1; o.write(f'DIFF {n} {a} {b}\n')
    if a[0]!=b[0]: c['verdict']+=1
o.write('END '+json.dumps(c)+'\n')
