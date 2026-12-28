"""輪の関数を K 段に開いた写しを作る（断られた先を見るための道具）。 unroll.py FILE K"""
import re,sys
s=open(sys.argv[1]).read(); K=int(sys.argv[2])
parts=re.split(r'(?m)^(?=(?:export\(c\) )?fn |struct |sum )',s)
F={}
for p in parts:
    m=re.match(r'fn (\w+)\(',p)
    if m: F[m[1]]=p
calls={f:{g for g in F if re.search(r'\b%s\('%g,b[b.index('{'):] )} for f,b in F.items()}
def reach(f):
    S=set(); st=[f]
    while st:
        for g in calls[st.pop()]:
            if g not in S: S.add(g); st.append(g)
    return S
C={f for f in F if f in reach(f)}
C-={'evaluate'}
print(sorted(C),file=sys.stderr)
post=[]; seen=set()
def dfs(f):
    seen.add(f)
    for g in sorted(calls[f]&C):
        if g not in seen: dfs(g)
    post.append(f)
for f in F:
    if f not in C and calls[f]&C:
        for g in sorted(calls[f]&C):
            if g not in seen: dfs(g)
for f in sorted(C):
    if f not in seen: dfs(f)
order={f:-i for i,f in enumerate(post)}
def base(t):
    t=t.strip()
    if t.startswith('Option'): return t+'::None'
    return {'unit':'unit','bool':'false','Eval':'Eval::Value(i64(0))'}.get(t) or f'{t}(0)'
out=[]
for p in parts:
    m=re.match(r'fn (\w+)\(',p)
    if not m or m[1] not in C:
        out.append(re.sub(r'\b(%s)\('%'|'.join(C),r'\1__0(',p)); continue
    head=re.match(r'fn \w+(\(.*?\)) -> ([^{]*)\{',p,re.S)
    for k in range(K):
        q=re.sub(r'\b(%s)\('%'|'.join(C),lambda x:f'{x[1]}__{k+(order[x[1]]<=order[m[1]])}(',p); q=re.sub(r'^fn \w+\(',f'fn {m[1]}__{k}(',q); 
        q=re.sub(r'(-> [^{]*\{)',lambda x:x[1]+f' let mark__ = u64({77000000+10*sorted(C).index(m[1])+k});',q,count=1)
        out.append(q)
    free='let Parcel { data, attempts } = parcel; release_heap(data); ' if 'parcel: Parcel' in head[1] else ''
    out.append(f'fn {m[1]}__{K}{head[1]} -> {head[2]}{{ let mark__ = u64({77000009+10*sorted(C).index(m[1])}); {free}assert(false); {base(head[2])} }}\n\n')
sys.stdout.write(''.join(out))
