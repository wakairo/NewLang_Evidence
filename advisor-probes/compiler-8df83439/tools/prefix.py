import re,sys
f,tag=sys.argv[1:]; s=open(f).read(); L=s.split('\n')
st=[i for i,l in enumerate(L) if re.match(r'(export\(c\) )?fn ',l)]
for k in range(len(st)-1,0,-1):
    if k%2 and k<len(st)-14: continue
    name=re.search(r'fn (\w+)',L[st[k-1]])[1]
    open(f'/tmp/split/{tag}.{k:02d}.{name}.nl','w').write('\n'.join(L[:st[k]])+'\nfn main() -> unit { unit }\n')
