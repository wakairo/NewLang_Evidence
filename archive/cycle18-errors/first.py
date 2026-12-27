"""first.py 'COMPILER OPTIONS' DIR [names] : the first run alone. Which errors it names and which not,
diagnostics that name the same error again, and the same apart for those that rest on an
assumption. With "names" it says which errors are left out. With "precedence" two operators
in one expression are no error, as decided in #2560 on 2026-12-27."""
import sys,subprocess,re,json,pathlib,collections
from errs import found
comp,d=sys.argv[1].split(),pathlib.Path(sys.argv[2]); T=collections.Counter(); K=collections.Counter(); L=collections.Counter()
for j in sorted((d/'programs').glob('*.json')):
    keys=[k for k in json.loads(j.read_text())['errors'] if not('precedence' in sys.argv and k['why']=='two operators in one expression')]; r=subprocess.run([*comp,'--check',str(j.with_suffix('.nl'))],capture_output=True,text=True); ds=[]
    for l in (r.stdout+r.stderr).splitlines():
        m=re.match(r'.*?\.nl:(\d+):\d+-\d+:\d+: (\w+)(?:\([^)]*\))?(?:\[([^\]]*)\])?: (.*)',l)
        if m and m[2]!='note': ds.append(dict(lines=[int(m[1])],code=m[3],msg=m[4],assumed=False))
        elif ds:
            if m: ds[-1]['lines'].append(int(m[1]))
            if 'found after assuming' in l: ds[-1]['assumed']=True
    hit=set()
    for x in ds:
        h,s=found([x],[k for k in keys if k['id'] not in hit]); w='assumed' if x['assumed'] else 'plain'
        if h: hit|=h; T[w,'an error']+=1
        elif found([x],keys)[0]: T[w,'the same error again']+=1
        else: T[w,'no error']+=1
    for k in keys:
        K[k['kind'],k['id'] in hit]+=1
        if k['id'] not in hit: L[k['kind']]+=1; 'names' in sys.argv and print(j.stem,k['id'],k['kind'],k['line'],k['why'])
    b=subprocess.run([*comp,'--check',str(j.parent/(j.stem+'.right.nl'))],capture_output=True); T['right program refused']+=b.returncode!=0; T['wrong program accepted']+=r.returncode==0
print(dict(T)); print('named',{k:f'{K[k,True]}/{K[k,True]+K[k,False]}' for k in sorted({k for k,_ in K})})
