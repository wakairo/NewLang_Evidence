import json,sys,collections
A='/tmp/tm/archive'; sys.path[:0]=[A+'/cycle19-scale',A+'/cycle20-summary']
from concurrent.futures import ProcessPoolExecutor
STOP=' assert(usize(0) == usize(1));'
def ora(g,t):
    if g=='mix':
        import mix; return str(mix.oracle(t))
    import refs; return str(refs.oracle(t,400)[0])
def one(a):
    g,s,q=a; T=open(f'/tmp/w/n33/{g}-{s}.nl').read().split('\n'); i=int(q[0])-1; l=T[i]; j=l.index('{',int(q[3])-1)
    base=ora(g,'\n'.join(T)); u=list(T); u[i]=l[:j+1]+STOP+l[j+1:]; 
    if 'false' in q[4].split(',')[0]:
        d=0
        for z in range(j,len(l)):
            d+=(l[z]=='{')-(l[z]=='}')
            if d==0: break
        j=l.index('{',z); u=list(T); u[i]=l[:j+1]+STOP+l[j+1:]
    inside=ora(g,'\n'.join(u)); k=l.rindex('if',0,int(q[1])) ; u=list(T); before=l[:k].rstrip()
    u[i]=l[:k]+'if (true) {'+STOP+' unit } else { unit }; '+l[k:] if not before or before[-1] in ';{' else None
    reach=ora(g,'\n'.join(u)) if u[i] else '不明'
    return g,s,q[0],l[int(q[1])-1:int(q[3])-1],q[4][:28],'偽の注意' if inside!=base else '本当',('そこへ来る' if reach!=base else 'そこへ来ない') if u[i] else '不明',inside[:90]
J=[(g,s,q) for g in('mix','refs','refs-big') for g,s,r in json.load(open(f'/tmp/w/n33/{g}.json')) for q in r['b'][1] if q not in r['m'][1]]
c=collections.Counter()
with ProcessPoolExecutor(3) as ex:
    for r in ex.map(one,J): print(*r,sep=' | '); c[r[0],r[5],r[6]]+=1
print(dict(c))
