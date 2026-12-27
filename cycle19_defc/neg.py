# negative control: one change in the C must never be called equal
from defr2 import *
import random; r0=random.Random(1); R=[x for x in pickle.load(open('defcT.pkl','rb')) if x[2]]; n=miss=0; k=collections.Counter()
while n<6000:
    x=r0.choice(R); _,b=fns(x[2][2][1]); q=r0.choice(list(b)); L=b[q].split('\n')
    if len(L)<6: continue
    i=r0.randrange(2,len(L)-1); w=r0.choice(['drop','swap','num','var','op']); M=L[:]
    if w=='drop': del M[i]
    elif w=='swap': M[i-1],M[i]=M[i],M[i-1]
    elif w=='num': M[i]=re.sub(r'UINTMAX_C\((\d+)\)',lambda m:'UINTMAX_C(%d)'%(int(m[1])+1),M[i],count=1)
    elif w=='op': M[i]=re.sub(r' (<|\+|-|/|>=) ',lambda m:{'<':' <= ','+':' - ','-':' + ','/':' % ','>=':' > '}[m[1]],M[i],count=1)
    else:
        v=re.findall(norm.N,'\n'.join(L[:i])); u=re.findall(norm.N,M[i]); 
        if not v or not u: continue
        M[i]=M[i].replace(u[-1],r0.choice(v),1)
    if M==L or '(void)' in L[i] or (w=='swap' and '(void)' in L[i-1]): continue
    n+=1; a,c='\n'.join(L),'\n'.join(M); e=norm.norm(norm.forms(a)[0])==norm.norm(norm.forms(c)[0])
    k[w,e]+=1
    if e and miss<6: miss+=1; print(w,L[i-1:i+1],M[i-1:i+1])
print(n,k)
