"""count.py: pairs with the corrections taken out, and stops reported at a call counted as stops of the check. As it was run for PR 2505."""
import json,collections,re,sys
A='/home/user/NewLang_Evidence/archive/cycle10-span-args/'; n=sys.argv[1]
def bodies(t):
    L=t.split('\n'); fn={}; cur=None
    for i,l in enumerate(L,1):
        m=re.match(r'fn (\w+)',l)
        if m: cur=m[1]
        fn[i]=cur
    return L,fn
def leads(z,line):
    """is the reported line a call that leads to the function of the planned line?"""
    L,fn=bodies(z['source']); T={fn[z['line']]}
    for _ in range(3): T|={fn[i] for i,l in enumerate(L,1) if fn[i]!='main' and any(re.search(rf'\b{f}\(',l) and not l.startswith(f'fn {f}(') or re.search(rf'\{{.*\b{f}\(',l) for f in T)}
    return 0<line<=len(L) and any(re.search(rf'\b{f}\(',L[line-1]) for f in T if f!='main')
tot=collections.Counter(); X=[]; refused=collections.Counter()
for f,t in((A+'public.jsonl','spanpub'),('HIDDEN/hidden.jsonl','spanhid')):
    S=collections.defaultdict(dict)
    for z in map(json.loads,open(f)): S[z['pair']][z['expected']]=z
    R={x[0]:x for x in (l.rstrip('\n').split('\t') for l in open(f'r/{t}-{n}.tsv'))}
    for p,q in S.items():
        a,b=q['safe'],q['unsafe']; ra,rb=R[a['id']],R[b['id']]; src=a['source']
        why=''
        # Option<span<write>> given to a parameter Option<span<read>>
        opt={m[0] for m in re.findall(r'^fn (\w+)\([^)]*: Option<span<read',src,re.M) and [(x,) for x in re.findall(r'^fn (\w+)\([^)]*: Option<span<read',src,re.M)]}
        for l in src.split('\n'):
            if any(re.search(rf'\b{g}\(Option<span<write',l) for g in opt): why='Option<span<write>> given as Option<span<read>>'
            if re.search(r'let \w+ = Option<span',l): why=why or 'Option<span> kept in a local'
        k='excluded' if why else a['column']; w='direct' if a['place']=='direct' else 'function'
        if why: X.append((p,'public' if t=='spanpub' else 'hidden',a['column'],why)); assert ra[4]!='NATIVE' or n=='m',(p,why)
        v=rb[4]; g=ra[4]=='NATIVE'
        if v.startswith('target-elsewhere') and leads(b,int(rb[8])): v='target-check:call'
        r='ACCEPTED' if v=='ACCEPTED' else 'none' if not g else 'shown' if v.startswith('target-check') else 'other '+rb[7]
        tot[k,w,'all']+=1; tot[k,w,r]+=1
        if not g and not why: refused[ra[7],'product/rows' if any(x in a['axes'] for x in('elements:product','elements:rows')) else a['form'],w]+=1
        if r.startswith('other'): print(p,a['form'],b['line'],rb[5:9])
for k,v in sorted(tot.items()): print(*k,v)
print(refused); json.dump(X,open('x.json','w')); print(len(X),collections.Counter(x[1:] for x in X))
