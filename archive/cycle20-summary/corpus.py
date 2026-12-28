"""corpus.py OUT COMPILER-SOURCE R18DIR R19DIR: writes the fixed set of #2596 stage A as OUT/<group>/<id>.nl, and OUT/LIST.tsv
(group, id, sha256, does a function other than main get called, from Pank or from C). COMPILER-SOURCE is a checkout of main 64ecc574; R18DIR and R19DIR are the
originals of the independent R (Evidence 8465a196 and 829ee63b), unpacked. `corpus.py OUT --check LIST.tsv` compares with a list."""
import sys,json,glob,hashlib,re,pathlib,os
from concurrent.futures import ProcessPoolExecutor
A=pathlib.Path(__file__).resolve().parent.parent
def called(t):
    t=re.sub(r'//[^\n]*','',t); F=set(re.findall(r'\bfn\s+(\w+)\s*[(<]',t))-{'main'}-set(re.findall(r'\bextern\s*\(\s*c\s*\)\s*fn\s+(\w+)',t))   # a function of C has no body to open
    return bool(re.search(r'\bexport\s*\(\s*c\s*\)\s*fn\b',t)) or any(m[1] in F for m in re.finditer(r'(?<!fn )\b(\w+)\s*(?=\()',t))
def ref(a):
    import refs; s,big=a; return s,refs.make(s,big)[0]
def mixed(s):
    import mix,random; return s,mix.G(random.Random(s)).program()
def programs(src,r18,r19):
    for f in sorted(A.glob('cycle*/*.jsonl')):
        if int(re.search(r'cycle(\d+)',str(f))[1])>19: continue
        for i,l in enumerate(open(f)):
            d=json.loads(l)
            if 'source' in d: yield 'public',f'{f.parent.name}-{f.stem}-{i}',d['source']
    for f in sorted(pathlib.Path(src).rglob('*.nl')):
        r=f.relative_to(src)
        if r.parts[0] not in('b','build'): yield 'repository',str(r)[:-3].replace('/','--'),f.read_text(errors='replace')
    sys.path[:0]=[str(A/'cycle17-triples'),str(A/'cycle19-scale'),str(A/'cycle20-summary')]
    import triples
    for n,(t,o) in triples.programs(): yield 'triples',n.replace('/','.'),t+'\n'+(triples.calls(o) if n.endswith('/right') else 'fn main() -> unit { unit }\n')
    for g,P in(('plain8',['cycle18-plain/%s.nl'%n for n in('calendar','groups','again/hashes','intervals','again/json','matrix','maze','again/sheet')]),
               ('long3',['cycle17-scale/%s.nl'%n for n in('web','book','twice')]),('recursive',['cycle18-recursion/pank/*.nl']),
               ('levels',['cycle17-scale/calls*.nl','cycle18-scale/*.nl','cycle19-scale/owner/*.nl']),('lost',['cycle19-scale/lost-*/*.nl','cycle19-scale/slow-*/*.nl'])):
        for p in P:
            for f in sorted(A.glob(p)): yield g,f'{f.parent.name}-{f.stem}',f.read_text()
    for n,r in(('r18',r18),('r19',r19)):
        r=pathlib.Path(r); good,bad=('good','bad') if (r/'good').exists() else ('pos','neg')
        for k,d in(('good',good),('bad',bad)):
            for f in sorted((r/d).glob('*.pank')): yield f'{n}-{k}',f.stem,f.read_text()
    with ProcessPoolExecutor(4) as ex:
        for s,t in ex.map(mixed,range(60000000,60003000),chunksize=50): yield 'mix',str(s),t
        for s,t in ex.map(ref,[(1000000+i,False) for i in range(4000)],chunksize=50): yield 'refs',str(s),t
        for s,t in ex.map(ref,[(2000000+i,True) for i in range(800)],chunksize=20): yield 'refs-big',str(s),t
def main():
    out=pathlib.Path(sys.argv[1])
    if sys.argv[2]=='--check': want=open(sys.argv[3]).read(); have=(out/'LIST.tsv').read_text(); print('same' if want==have else 'DIFFERENT'); return
    L=[]; made=set()
    for g,n,t in programs(*sys.argv[2:5]):
        d=out/g
        if g not in made: d.mkdir(parents=True,exist_ok=True); made.add(g)
        b=t.encode(); (d/f'{n}.nl').write_bytes(b); L.append(f'{g}\t{n}\t{hashlib.sha256(b).hexdigest()}\t{int(called(t))}')
    (out/'LIST.tsv').write_text('\n'.join(L)+'\n'); import collections; print(len(L),collections.Counter(l.split('\t')[0] for l in L)); print('sha256 of LIST.tsv',hashlib.sha256((out/'LIST.tsv').read_bytes()).hexdigest())
if __name__=='__main__': main()
