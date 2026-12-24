"""For dangerous inputs still refused with another diagnosis: which node does the refused operation reach?"""
import re,csv,collections,sys
src=open('fuzz56.py').read()
src=src.replace("alive[inc[0]]=x; mem","alive[inc[0]]=x; LAB[inc[0]]=x; mem").replace("bad.append(('stale',why))","bad.append(('stale-arm' if LAB[i]>=3 else 'stale-outer',why))").replace("def runpath(","LAB={}\ndef runpath(")
g={'__name__':'m'}; exec(src,g)
def sites(seed):
    prog,dom=g['make'](int(seed)); out=collections.defaultdict(set); st=[[]]
    while st:
        pre=st.pop(); used=[]
        def ch(s,_):
            i=len(used); c=pre[i] if i<len(pre) else True; used.append(c); return c
        b,_=g['runpath'](prog,ch,dom)
        for i in range(len(pre),len(used)): st.append(used[:i]+[False])
        for k,s in b: out[s[1]].add(k)
    return out
for tag,res in(('base','../r-base/results.tsv'),('24 lines','../r-proto/results.tsv'),('all','../v/all2/results.tsv')):
    C=collections.Counter(); T=collections.Counter()
    for r in csv.DictReader(open(res),delimiter='\t'):
        T[r['outcome']]+=1
        if r['outcome']!='bad-other': continue
        t=open(f"/home/user/w/archive/cycle7/b-frozen-inputs/corpus/{r['seed'][:2]}/{r['seed']}.nl").read().split('\n'); l,c=map(int,r['pos'].split(':')[:2])
        k=re.findall(r'\blet ([a-z]\d+_?) = ',t[l-1][:c])[-1]; b=sites(r['seed'])
        C[(r['diag'],'+'.join(sorted(b[k])) if k in b else 'not the faulty operation')]+=1
    print(tag,dict(T)); [print('  ',v,k) for k,v in C.most_common()]
