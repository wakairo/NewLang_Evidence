def cases(r):
    B=2**63
    for k in range(80):
        n=r.choice([0,1,2,5,12]); iv=[]
        for _ in range(n):
            a=r.choice([r.randint(-20,20),-B,B-1,r.randint(-B,B-1)]); b=min(B-1,a+r.choice([0,1,3,2**62]))
            iv.append((a,b))
        bad=n and r.random()<.1
        if bad: iv[0]=(5,4)
        fl=[x for p in iv for x in p]
        if r.random()<.05: yield 'merge_intervals',[('out','i64',fl+[3])],-1,[None]; continue
        if bad: yield 'merge_intervals',[('out','i64',fl)],-1,[None]; continue
        o=[]
        for a,b in sorted(iv):
            if o and a<=o[-1][1]+1: o[-1][1]=max(o[-1][1],b)
            else: o.append([a,b])
        f=[x for p in o for x in p]
        yield 'merge_intervals',[('out','i64',fl)],len(o),[f+[None]*(len(fl)-len(f))]
