"""merge.py OUT FILE...: distinct programs in one unit. main calls each main."""
import re,sys
out=[];mains=[]
for i,f in enumerate(sys.argv[2:]):
    s=open(f).read(); s=re.sub(r'//[^\n]*','',s); s='\n'.join(l for l in s.split('\n') if l.strip())
    n=set(re.findall(r'\b(?:fn|struct|sum|type|label)\s+(\w+)',s))
    if n: s=re.sub(r'\b('+'|'.join(sorted(n,key=len,reverse=True))+r')\b(?!\s*:)',r'\1_%d'%i,s)
    if re.search(r'fn main_%d\(\)'%i,s): mains.append(f'main_{i}();')
    out.append(s)
open(sys.argv[1],'w').write('\n'.join(out)+'\nfn main() -> unit { '+' '.join(mains)+' unit }\n')
