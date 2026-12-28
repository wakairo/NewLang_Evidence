"""limits.py OUT: right and wrong programs that come near the inner limits of the compiler, or that were found slow or hungry (#2615, cycle 21).
OUT/<kind>/<name>.nl, OUT/LIST.tsv (kind, name, first and last line where a wrong one is wrong, or 0 0, sha256).
  words    #2613: a counter `line + 1` without its guard, beside a call that compares 2 to 6 words; -ok has the guard. The one without it is right too (line <= at + 1), only hard to prove. Variants: the line is not
           given to the call, two counters, the guard is a condition of the loop, the comparison is in a loop of its own
  continue one loop with 5 to 120 `continue`, the sum c without its guard (-ok has it)
  near     15 ladders of ../cycle20-summary/nearlimit.py, seed 2615
  long     the 500-line functions of ../cycle20-sets/long.py that jump in time (steps, kinds, mixed, vm; seed 2 and 3; right and with a late fault)
  waiting  the 17-line function of R's L1 and its variants, by the owner's advisor (Evidence, advisor-probes/compiler-8df83439)
  writes   the same loop, but the call does change what the proof needs: these are wrong and must stay refused
  single   lost-h2 and slow-cut of ../cycle20-summary"""
import sys,pathlib,hashlib,subprocess,random,json
H=pathlib.Path(__file__).resolve().parent; A=H.parent; W=['red','blue','green','white','violet','magenta']
ln=lambda t,s:t[:t.index(s)].count('\n')+1
def words(n,ok,var):
    eq=lambda w:' && '.join([f'n == usize({len(w)})']+[f'read(element(in, s + usize({i}))) == u8({ord(c)})' for i,c in enumerate(w)])
    t='struct Row { ok: bool, kind: u8, from: usize, line: usize }\n'
    if var=='loop':
        t+='fn same(in: span<read,u8>, s: usize, w: span<read,u8>) -> bool {\n    loop (i = usize(0)) {\n        if (i >= len(w)) { return true; } else { unit };\n        if (s >= len(in) || i >= len(in) - s) { return false; } else { unit };\n        if (read(element(in, s + i)) != read(element(w, i))) { return false; } else { unit };\n        continue(i + usize(1));\n    }\n}\n'
        one=lambda k,w:f'    if (k == u8({k})) {{ let a = Array<u8,{len(w)}>{{{", ".join(f"u8({ord(c)})" for c in w)}}}; return loan_read(a) {{ |r| n == usize({len(w)}) && same(in, s, array_span(r)) }}; }} else {{ unit }};\n'
    else: one=lambda k,w:f'    if (k == u8({k})) {{ return {eq(w)}; }} else {{ unit }};\n'
    t+='fn word(in: span<read,u8>, s: usize, n: usize, k: u8) -> bool {\n    if (s > len(in) || n > len(in) - s) { return false; } else { unit };\n'+''.join(one(k+1,w) for k,w in enumerate(W[:n]))+'    false\n}\n'
    t+='fn color(in: span<read,u8>, s: usize, n: usize) -> u8 {\n'+''.join(f'    if (word(in, s, n, u8({k+1}))) {{ return u8({k+1}); }} else {{ unit }};\n' for k in range(n))+'    u8(0)\n}\n'
    t+='''fn row(in: span<read,u8>, from: usize, to: usize, line: usize) -> Row {
    if (from >= to || to > len(in)) { return Row { ok: false, kind: u8(0), from: from, line: line }; } else { unit };
    let k = color(in, from, to - from);
    if (k == u8(0)) { return Row { ok: false, kind: u8(0), from: from, line: line }; } else { unit };
    Row { ok: true, kind: k, from: from, line: line }
}
'''
    two=var=='two'; big='usize(1000000000)'; d='line' if not two else 'line + names'
    g=f'        if (line >= {big}) {{ return line; }} else {{ unit }};\n' if ok and var!='head' else ''
    if two and ok: g+=f'        if (names >= {big}) {{ return line; }} else {{ unit }};\n'
    head='at >= len(in)'+(f' || line >= {big}' if ok and var=='head' else ''); N=', names = usize(0)' if two else ''; n0=', names' if two else ''; n1=', names + usize(1)' if two else ''
    t+=f'''export(c) fn count(nonnull in: span<read,u8>) -> usize {{
    loop (from = usize(0), at = usize(0), line = usize(1), depth = usize(0){N}) {{
        if ({head}) {{ return line; }} else {{ unit }};
        if (read(element(in, at)) != u8(10)) {{ continue(from, at + usize(1), line, depth{n0}); }} else {{ unit }};
        if (at == from) {{ return line; }} else {{ unit }};
{g}        let r = row(in, from, at, {"usize(0)" if var=="apart" else "line"});
        if (!r@ok) {{ return line; }} else {{ unit }};
        let k = r@kind;
        if (k == u8(1)) {{ if (depth >= {big}) {{ return line; }} else {{ unit }}; continue(at + usize(1), at + usize(1), line + usize(1), depth + usize(1){n1}); }} else {{ unit }};
        if (k == u8(2)) {{
            if (depth == usize(0)) {{ return usize(0); }} else {{ unit }};
            continue(at + usize(1), at + usize(1), line + usize(1), depth - usize(1){n0});
        }} else {{ continue(at + usize(1), at + usize(1), line + usize(1), depth{n1}); }}
    }}
}}
'''
    a=ln(t,'export(c) fn'); return t,0 if ok else a,0 if ok else t.count('\n')
def many(n,ok):
    t='fn f(s: span<read,u8>) -> usize {\n    loop (i = usize(0), c = usize(0)) {\n        if (i >= len(s)) { break c; } else { unit };\n'+('        if (c > usize(1000000)) { break c; } else { unit };\n' if ok else '')
    t+=''.join(f'        if (read(element(s, i)) == u8({k})) {{ continue(i + usize(1), c + usize({k%5+1})); }} else {{ unit }};\n' for k in range(n))+'        continue(i + usize(1), c);\n    }\n}\nfn main() -> unit { unit }\n'
    return t,0 if ok else 2,0 if ok else t.count('\n')
BYTE='usize(read(element(text, i))) * usize(100)'
SHAPES={'room':f'        if (read(w@number) >= usize(1000)) {{ return usize(1); }} else {{ unit }};\n        change(w, {BYTE});\n        let more = usize(1000) - read(w@number);\n',
        'index':f'        if (read(w@number) >= len(text)) {{ return usize(1); }} else {{ unit }};\n        change(w, {BYTE});\n        let more = usize(read(element(text, read(w@number))));\n'}
BRANCH='origin/claude/project-thread-g185rt'
def writes():
    # what was checked before the call is used after it: wrong when the call writes there, right (-ok) when it writes another field
    ways={'direct':('w: ref<write,Pos>','    store(w@number, n);\n','w@number'),'whole':('w: ref<write,Pos>','    store(w, Pos { start: usize(0), number: n });\n','w@number'),
          'field':('w: ref<write,Pos>','    set(w@number, n);\n','w@number'),'swap':('w: ref<write,Pos>','    let old = replace(w@number, n);\n','w@number')}
    for k,(p,b,_) in ways.items():
        for hit in(1,0):
            body=b if hit else b.replace('w@number, n','w@other, n').replace('store(w, Pos { start: usize(0), number: n })','store(w@start, n)')
            t='struct Pos { start: usize, number: usize, other: usize }\n'
            body=body.replace('number: n }','number: n, other: n }')
            t+='fn set(x: ref<write,usize>, n: usize) -> unit { store(x, n); }\nfn change(w: ref<write,Pos>, n: usize) -> unit {\n'+body+'}\n'
            for shape,use in SHAPES.items():
                x=t+'fn all(w: ref<write,Pos>, text: span<read,u8>) -> usize {\n    loop (i = usize(0), sum = usize(0)) {\n        if (i >= len(text)) { return sum % usize(7); } else { unit };\n'+use+'        continue(i + usize(1), sum % usize(1000) + more);\n    }\n}\nfn main() -> unit { unit }\n'
                yield shape+'-'+k+('' if hit else '-ok'),x,ln(x,'fn all') if hit else 0,x.count('\n') if hit else 0
def programs():
    for n in range(2,7):
        for var in('plain','apart','two','head','loop'):
            for ok in(0,1):
                if var=='head' and not ok: continue
                yield ('words',f'{var}-{n}{"-ok" if ok else ""}',*words(n,ok,var))
    for n in(5,10,20,30,60,120):
        for ok in(0,1): yield ('continue',f'{n}{"-ok" if ok else ""}',*many(n,ok))
    sys.path.append(str(A/'cycle20-summary')); import nearlimit
    r=random.Random(2615)
    for _ in range(15):
        for k,t in nearlimit.ladder(r.randrange(10**9)): yield 'near',k,t,0,0
    b=[l for l in subprocess.run(['git','-C',str(A),'ls-tree','--name-only',BRANCH,'advisor-probes/compiler-8df83439/waiting/','advisor-probes/compiler-8df83439/memory/','--full-name','--full-tree'],capture_output=True,text=True,check=True).stdout.split() if l.endswith('.nl')]
    for f in b: yield 'waiting',pathlib.Path(f).stem,subprocess.run(['git','-C',str(A),'show',f'{BRANCH}:{f}'],capture_output=True,text=True,check=True).stdout,0,0
    for x in writes(): yield ('writes',*x)
    for f in('aa36b054/lost-h2.nl','85f344d7/slow-cut.nl'): yield 'single',pathlib.Path(f).stem,(A/'cycle20-summary/results'/f).read_text(),0,0
def main():
    out=pathlib.Path(sys.argv[1]); R=[]; import tempfile,re,collections
    P=list(programs())
    with tempfile.TemporaryDirectory() as d:
        subprocess.run([sys.executable,str(A/'cycle20-sets/long.py'),'--write',d],check=True,capture_output=True)
        for f in sorted(pathlib.Path(d).glob('*-500-[23]-*.nl')):
            if f.stem.endswith(('good','late')): P.append(('long',f.stem,f.read_text(),0,0))
    for k,n,t,a,b in P:
        (out/k).mkdir(parents=True,exist_ok=True); (out/k/(n+'.nl')).write_text(t); R.append((k,n,a,b,hashlib.sha256(t.encode()).hexdigest()))
    (out/'LIST.tsv').write_text(''.join('\t'.join(map(str,r))+'\n' for r in R)); print(len(R),dict(collections.Counter(r[0] for r in R)))
if __name__=='__main__': main()
