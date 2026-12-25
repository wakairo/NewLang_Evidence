# 正しいくり返しを1〜3か所だけ乱数で変え、受理された物を解釈器（interp.py）で全部の入力で動かす。危険なのに受理なら !!!。
# SEC=秒 python3 loopmut.py 開始 終了 newlangc [mainのnewlangc]   PRINT=1 で例を表示。二つ目は、mainが受理して候補が断る例（LOST）を見る。
import sys,os,random,time,re,collections,subprocess
from concurrent.futures import ThreadPoolExecutor
import loops
from interp import verdict
HEAP=os.environ.get('HEAP','1')=='1'
# the loop also changes a field that a length depends on, or copies
X={'field-count':('let o = R { a: usize(0), b: n }; let z = loan_write(o) { |w| loop (i = usize(0)) { if (i < len(s)) { let v = read(w@a); if (v < i) { store(w@a, i); unit } else { store(w@a, usize(0)); unit }; continue(i + usize(1)); } else { break i; } } }; z','let q = subspan(s, usize(0), k); let g = len(s) - o@a;'),
 'pair-down':('if (n <= len(s)) { if (n <= len(t)) { loop (p = n, q = n) { if (usize(0) < p) { let a = read(element(s, p - usize(1))); if (c) { continue(p - usize(1), p); } else { if (usize(0) < q) { let b = read(element(t, q - usize(1))); continue(p - usize(1), q - usize(1)); } else { break q; } } } else { break q; } } } else { return usize(0); } } else { return usize(0); }','let w = subspan(t, usize(0), k);'),
 'three':('if (n <= len(s)) { loop (i = usize(0), a = usize(0), b = usize(0)) { if (i < n) { if (c) { continue(i + usize(1), a + usize(1), b); } else { if (a < i) { continue(i + usize(1), a, b + usize(1)); } else { continue(i + usize(1), a, i); } } } else { break a; } } } else { return usize(0); }','let w = subspan(s, usize(0), k); let g = n - k;'),
 'skip':('loop (i = usize(0), f = usize(0)) { if (i < len(s)) { let e = read(element(s, i)); let r = len(s) - i; if (e == u8(0)) { if (usize(1) < r) { continue(i + usize(2), f + usize(1)); } else { break f; } } else { let g = read(element(s, f)); continue(i + usize(1), f); } } else { break f; } }','let w = len(s) - k;')}
BASE=[(L,U) for n,(L,U,_) in loops.C.items() if HEAP or 'heap_array' not in L]+list(X.values())*2
TOK=re.compile(r'usize\(\d+\)|len\([a-z]\)|\b[a-z]\w?\b(?!\()|<=|<|==|\+|-|\bcontinue\([^;]*\);')
def mutate(R,t):
    for _ in range(R.choice([0,1,1,1,2,2,3])):
        k=R.random()
        if k<.3: # an early way out no longer leaves, or a condition says nothing
            y=[x for x in re.finditer(r'return usize\(0\);|if \([^{}]*\) \{',t)]
            if y:
                x=R.choice(y); r=R.choice(['unit','break i;']) if x.group(0)[0]=='r' else 'if (c) {'
                t=t[:x.start()]+r+t[x.end():]; continue
        m=[x for x in TOK.finditer(t) if x.group(0) not in('if','u8','is') and t[x.end():x.end()+3]!=' = ']
        x=R.choice(m); g=x.group(0); names=[y.group(0) for y in m if re.fullmatch(r'[a-z]\w?|len\([a-z]\)|usize\(\d\)',y.group(0))]
        if g in('<','<=','=='): r=R.choice(['<','<=','=='])
        elif g in'+-': r=R.choice('+-')
        elif g.startswith('continue'):
            a=re.fullmatch(r'continue\((.*)\);',g).group(1).split(', '); i=R.randrange(len(a)); k=R.random()
            if k<.4 and len(a)>1: j=R.randrange(len(a)); a[i],a[j]=a[j],a[i]
            elif k<.7: a[i]=R.choice(a)
            else: a[i]=a[i].split(' ')[0]
            r='continue('+', '.join(a)+');'
        elif g.startswith('usize('): r=R.choice(['usize(0)','usize(1)','usize(2)',R.choice(names)])
        else: r=R.choice(names)
        t=t[:x.start()]+r+t[x.end():]
    return t
def gen(seed):
    R=random.Random(seed); L,U=R.choice(BASE)
    if R.random()<.25: L2,U2=R.choice(BASE); U=U+(U2 if R.random()<.7 else '')
    ps=[p for p in loops.PLACE.values() if p(L,U)]; b=R.choice(ps)(L,U)
    return loops.text(mutate(R,b))
def go(a):
    k,seed=a; t=gen(seed); r=[loops.chk(K,t) for K in k]; v=None
    if 'OK' in r:
        try: v=verdict(t,loops.IN)[0]
        except (SyntaxError,KeyError,IndexError,TypeError,AttributeError) as e: v=None; r.append('INTERP '+repr(e)[:60])
        if v is None and r[0]=='OK': r.append('C17 '+loops.chk(k[0],loops.called(t) if 'NOCALL' in os.environ else t,()))
    return seed,t,r,v
if __name__=='__main__':
    a,b,K=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3:]; t0=time.time(); SEC=float(os.environ.get('SEC','60')); C=collections.Counter(); last=a
    with ThreadPoolExecutor(4) as ex:
        for lo in range(a,b,64):
            if time.time()-t0>SEC: break
            for seed,t,r,v in ex.map(go,[(K,s) for s in range(lo,min(b,lo+64))]):
                last=seed; C[r[0]]+=1
                for x in r[len(K):]: C[x]+=1
                if r[0]=='OK': C['accepted '+('good' if v is None else 'BAD')]+=1
                if 'CRASH' in r: print('CRASH',seed)
                if r[0]=='OK' and 'DUMP' in os.environ: open(os.path.join(os.environ['DUMP'],f'{seed}.nl'),'w').write(t)
                if r[0]=='OK' and v: print('!!!',seed,v); print(t if 'PRINT' in os.environ else '',end='')
                if len(K)>1 and r[1]=='OK' and r[0]!='OK': C['LOST' if v is None else 'main accepts BAD']+=1; print('LOST' if v is None else 'main !!!',seed,r[0]) if 'PRINT' in os.environ else 0
    print('seeds',a,last,C.most_common(16))
