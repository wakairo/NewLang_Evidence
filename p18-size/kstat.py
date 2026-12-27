import collections,re
src=open('/home/user/w/p2567/scale/book.nl').read()
cur=collections.defaultdict(set)
for l in open('/tmp/p18/k.txt'):
    if l[0]=='K':
        w=l.split(); cur[int(w[1])].add(tuple(w[2:]))
c=sorted(cur.items(),key=lambda x:-len(x[1]))
print(sum(len(v) for v in cur.values()))
for f,v in c[:8]:
    ls=collections.Counter(len(k) for k in v); L=ls.most_common(1)[0][0]
    g=[k for k in v if len(k)==L]; d=[i for i in range(L) if len({k[i] for k in g})>1]
    print(f,len(v),ls.most_common(4),'diff pos',[(i,len({k[i] for k in g}),sorted({k[i] for k in g})[:3]) for i in d][:14])
