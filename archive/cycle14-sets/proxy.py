"""the same programs with a Copy struct in the place of HeapArray: does main read the spelling and give the same values?"""
import json,re,subprocess,collections,sys
def proxy(s):
    s=re.sub(r'HeapArray<\w+>','Hx',s)
    s=re.sub(r'try_heap_array<\w+>\(','mkx(',s).replace('release_heap(','rlx(')
    s=re.sub(r'array_span\(([\w@]+)\)',r'\1',s)
    s=re.sub(r'fn at\(.*?\n(?=fn )','fn at(s: ref<read,Hx>, i: usize) -> usize {\n let h = read(s);\n if (i < h@n) {\n if (i == usize(0)) { h@v } else { usize(0) } }\n else { usize(80) } }\n',s,flags=re.S)
    s=re.sub(r'fn put\(.*?\n(?=fn |sum |struct )','fn put(s: ref<write,Hx>) -> unit {\n let h = read(s);\n if (usize(0) < h@n) { store(s, Hx { n: h@n, v: usize(7) }) }\n else { unit } }\n',s,flags=re.S)
    s=re.sub(r'span<read,\w+>','ref<read,Hx>',s)
    return 'struct Hx { n: usize, v: usize }\nfn mkx(n: usize) -> Option<Hx> { Option<Hx>::Some(Hx { n: n, v: usize(0) }) }\nfn rlx(h: Hx) -> unit { unit }\n'+s
if __name__=='__main__':
    sys.path.insert(0,'/home/user/NewLang_Evidence/archive/cycle9-next-set'); import measure as m
    m.MASKS=[0]
    from multiprocessing import Pool
    Z=[z for h in ('public','hidden') for z in map(json.loads,open(f't/own-{h}.jsonl')) if z['expected']=='safe']
    global go
    def go(z): return m.measure('./main',proxy(z['strict']),'gcc-14')
    with Pool(4) as p: R=p.map(go,Z,8)
    C=collections.Counter((z['form'],z['carry'],*r[:3]) for z,r in zip(Z,R)); print(*sorted(C.items()),sep='\n')
    for z,r in zip(Z,R):
        if r[1]!='ok': print(r); print(proxy(z['strict'])); break
