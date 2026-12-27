from defc import *
C=collections.Counter; K=C(); KS=C(); ex={}; fnsn=0; files=set(); tot=0
for s in('','T'):
    for x in pickle.load(open(f'defc{s}.pkl','rb')):
        if not x[2]: continue
        src=open(x[0],errors='replace').read(); own=set(re.findall(r'struct (\w+)[^{]*\{[^}]*(?:HeapArray|ptr|Allocation|OneBacking|LifetimeDomain|Slot)',src))
        for l in x[2][2][2]:
            tot+=1
            if l[1] not in('refused','no-c'): continue
            m=re.search(r'fn '+re.escape(l[0])+r'\s*(?:<[^>]*>)?\s*\(([^)]*)\)\s*->\s*([^{]+)',src); sig=(m[1]+' -> '+m[2]) if m else '?'
            k=set()
            for w in re.findall(r'ref_own|\w+',sig):
                if w in('LifetimeDomain','Allocation','Storage','Slot','ptr','OneBacking','HeapArray','UniquePtr','Option'): k.add(w)
                if w in own: k.add('struct with owner/ptr')
            K[tuple(sorted(k)),l[2]]+=1; ex.setdefault((tuple(sorted(k)),l[2]),(x[0],l[0],' '.join(sig.split())[:160]))
print(tot); 
for a,n in K.most_common(40): print(n,a,ex[a])
