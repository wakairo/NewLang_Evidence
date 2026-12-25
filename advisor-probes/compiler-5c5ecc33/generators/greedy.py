import sys,itertools
rows={}
for l in sys.stdin.read().split('\n')[1:]:
    p=l.split('\t')
    if len(p)>1 and p[1]: rows[p[0]]=set(p[1].split(','))
print(len(rows),'blocked')
F=sorted(set().union(*rows.values()))
cnt={f:sum(f in r for r in rows.values()) for f in F}
only={f:sum(r=={f} for r in rows.values()) for f in F}
for f in sorted(F,key=lambda f:-cnt[f]): print(f,'関わる',cnt[f],'それだけ',only[f])
n=lambda s:7+sum(r<=set(s) for r in rows.values())
A={'範囲の引数','無いことがある範囲','struct内のバッファ','実行時長の確保'}
print('adopted',n(A),[k for k,r in rows.items() if r<=A])
for k in (1,2,3):
    best=max(n(A|set(c)) for c in itertools.combinations(F,k)); print('adopted +',k,best,[c for c in itertools.combinations([f for f in F if f not in A],k) if n(A|set(c))==best][:4])
