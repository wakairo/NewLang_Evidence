# one guard forgotten: from each good original, drop one early exit, or one side of one &&
import re,random,sys,glob,os,hashlib
src,out,n=sys.argv[1],sys.argv[2],int(sys.argv[3]); rnd=random.Random(int(sys.argv[4])); os.makedirs(out,exist_ok=True)
def close(s,i):
    d=0
    for j in range(i,len(s)):
        if s[j] in '{(': d+=1
        elif s[j] in '})':
            d-=1
            if d==0: return j
P=[]
for f in sorted(glob.glob(src+'/*.nl')):
    s=open(f).read(); b=os.path.basename(f)[:-3]
    for m in re.finditer(r'\bif \(',s):
        c=close(s,m.end()-1); k=re.match(r'\) \{\s*(return|continue)\b',s[c:])
        if k:
            e=close(s,c+2); t=re.match(r'\} else \{ ?(unit)? ?\};',s[e:])
            if t: P.append((b,'exit',s[:m.start()]+s[e+t.end():]))
        cond=s[m.end():c]
        for op in (' && ',' || '):
            if op in cond and '(' not in cond.split(op)[0].replace('usize(','').replace('u8(','').replace('len(',''):
                q=cond.split(op,1); P.append((b,'cond',s[:m.end()]+q[1]+s[c:]))
rnd.shuffle(P); cnt={}
for b,k,s in P:
    if cnt.get(b,0)>=n: continue
    i=cnt[b]=cnt.get(b,0)+1; open(f'{out}/{b}.{k}{i}.nl','w').write(s)
print(sum(cnt.values()),len(cnt))
