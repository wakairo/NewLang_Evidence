#!/usr/bin/env python3
"""leftwork.py NEWLANGC REMAINING.py SEED PROGRAMS [-v] -- does the tool that tells the remaining work (#2677, cycle36/rest) tell the truth?
A program is 1 to 4 pieces, each with its own functions; a piece lacks a known number of grounds (marks #) at known places, whose cause is known because the piece is written for it. Judged:
  exit      the tool's exit and verdict are those of the compiler
  count     `complete` only if putting every condition told (this file does it, at its own marks) makes the program accepted; the sites told are the sites that lack a ground, no more, no fewer
  lie       every fact told as known is run: for many inputs, before the assert of its site, after the asserts of all the others
  callers   a caller told as `holds already` never breaks the condition when it runs; one written to hold by a constant is not told as failing
  place     where the ground breaks is one of the answers fixed in the piece
  omitted   facts that the piece fixes as known (an enclosing if, an assert that is there) are told"""
import collections,json,os,random,re,subprocess,sys,tempfile
from concurrent.futures import ThreadPoolExecutor
T8='let t_ = Array<u8,8>{u8(2), u8(7), u8(1), u8(8), u8(2), u8(8), u8(1), u8(8)}; '
AT=lambda i:f'{T8}loan_read(t_) {{ |q| #read(element(array_span(q), usize({i}))) }}'
B='fn bump@(w: ref<write,u8>, v: u8) -> u8 { store(w, v); v }\nfn two@(x: u8, y: u8) -> u8 { x / u8(2) + y / u8(2) }\n'
GO='fn g@(a: u8, b: u8) -> u8 { let z = u8(1); loan_write(z) { |w| f@(w, a, b) } }\n'
# a site in « » is an expression: its asserts and facts are put in a block there, where the value is used
# name: (text with @ for the number of the piece, entry expression of a and b, [(function, {where answers}, {whose answers} or None, {caller: truth or None}, [must be told])], other fault)
PIECE={
'sum of parameters':('fn f@(x: u8, y: u8) -> u8 { #x + y }\nfn g@(a: u8, b: u8) -> u8 { f@(a % u8(100), b % u8(100)) }\nfn h@(a: u8, b: u8) -> u8 { f@(a, b) }\n','g@(a, b) / u8(2) + h@(a, b) / u8(4)',[('f',{'parameter'},{'x','y'},{'g':True,'h':False},[])]),
'shadowed by another parameter':('fn f@(n: u8, k: u8) -> u8 { if (k < u8(250)) { let n = k; #n - u8(3) } else { k } }\nfn g@(a: u8) -> u8 { f@(u8(9), a) }\nfn h@(a: u8) -> u8 { f@(a, u8(9)) }\n','g@(a) / u8(2) + h@(b) / u8(4)',[('f',{'parameter'},{'k'},{'g':False,'h':True},[])]),
'shadowed inside an arm':('fn f@(n: u8, k: u8) -> u8 { if (n < u8(5)) { let n = k; #n + u8(200) } else { u8(0) } }\n','f@(a, b)',[('f',{'parameter'},{'k'},{},[])]),
'result through a struct':('struct S@ { p: u8, q: u8 }\nfn mk@(x: u8) -> S@ { S@ { p: x / u8(2), q: x % u8(8) } }\nfn f@(x: u8) -> u8 { let S@ { p, q } = mk@(x); '+AT('p')+' }\n','f@(a)',[('f',{'result','memory'},None,{},[])]),
'result of a function':('fn low@(x: u8) -> u8 { x / u8(3) }\nfn f@(x: u8) -> u8 { let k = low@(x); '+AT('k')+' }\n','f@(a)',[('f',{'result'},{'low@'},{},[])]),
'a number that turns':('fn f@(n: u8) -> u8 { loop (i = u8(0), j = u8(0)) { if (i < n) { #continue(i + u8(1), j + u8(7)); } else { break j; } } }\n','f@(a)',[('f',{'loop'},{'j'},{},['i < n'])]),
'two numbers turn, one is guarded':('fn f@(n: u8) -> u8 { loop (i = u8(0), j = u8(3), k = u8(1)) { if (i < n) { if (j < u8(200)) { #continue(i + u8(1), j + u8(2), k + u8(5)); } else { break k; } } else { break j; } } }\n','f@(a)',[('f',{'loop'},{'k'},{},['j < u8(200)'])]),
'arms of an if':('fn f@(c: bool, x: u8, y: u8) -> u8 { let k = if (c) { x % u8(5) } else { y / u8(9) }; '+AT('k')+' }\n','f@(a < b, a, b)',[('f',{'join'},{'k'},{},[])]),
'arms of a match':('fn f@(o: Option<u8>) -> u8 { let k = match o { Some(v) => { v }, None => { u8(3) }, }; '+AT('k')+' }\nfn g@(a: u8) -> u8 { f@(Option<u8>::Some(a % u8(8))) }\n','g@(a)',[('f',{'join','parameter','memory'},None,{'g':True},[])]),
'a field behind a ref':('struct R@ { a: u8, b: u8 }\nfn f@(r: ref<read,R@>) -> u8 { let i = read(r@b); '+AT('i')+' }\nfn g@(a: u8, b: u8) -> u8 { let z = R@ { a: a % u8(8), b: b }; loan_read(z) { |r| f@(r) } }\n','g@(a, b)',[('f',{'memory'},None,{'g':None},[])]),
'written, then read':('fn f@(w: ref<write,u8>, v: u8) -> u8 { store(w, v); let i = read(w); '+AT('i')+' }\nfn g@(a: u8) -> u8 { let z = u8(0); loan_write(z) { |w| f@(w, a) } }\n','g@(a)',[('f',{'memory','parameter'},None,{'g':None},[])]),
'an element as an index':('fn f@(s: span<read,u8>) -> u8 { if (usize(1) < len(s)) { let i = read(element(s, usize(1))); '+AT('i')+' } else { u8(0) } }\nfn g@(a: u8) -> u8 { let z = Array<u8,2>{u8(1), a}; loan_read(z) { |r| f@(array_span(r)) } }\n','g@(a)',[('f',{'memory'},None,{'g':None},[])]),
'a number of C':('fn f@(x: u8) -> u8 { let i = from_c(x); '+AT('i')+' }\n','f@(a)',[('f',{'C'},None,{},[])]),
'division':('fn f@(x: u8, d: u8) -> u8 { #x / d }\nfn g@(a: u8, b: u8) -> u8 { f@(a, b % u8(5) + u8(1)) }\nfn h@(a: u8, b: u8) -> u8 { f@(u8(7), b) }\n','g@(a, b) / u8(2) + h@(a, b) / u8(4)',[('f',{'parameter'},{'d'},{'g':True,'h':False},[])]),
'conversion':('fn f@(n: usize) -> u8 { #u8(n) }\nfn g@(a: u8) -> u8 { f@(usize(a) + usize(a)) }\nfn h@(a: u8) -> u8 { f@(usize(a)) }\n','g@(a) / u8(2) + h@(a) / u8(4)',[('f',{'parameter'},{'n'},{'g':False,'h':True},[])]),
'inside an if that helps a little':('fn f@(x: u8) -> u8 { if (x < u8(20)) { '+AT('x')+' } else { u8(1) } }\nfn g@(a: u8) -> u8 { f@(a) }\n','g@(a)',[('f',{'parameter'},{'x'},{'g':False},['x < u8(20)'])]),
'after an assert that is too weak':('fn f@(x: u8) -> u8 { assert(x < u8(16)); '+AT('x')+' }\n','f@(a % u8(16))',[('f',{'parameter'},{'x'},{'go':None},['x < u8(16)'])]),
'two sites, two parameters':('fn f@(x: u8, y: u8) -> u8 { #let p = x + u8(50); #let q = y - u8(50); if (p < q) { p } else { q } }\n','f@(a, b)',[('f',{'parameter'},{'x'},{'go':None},[]),('f',{'parameter'},{'y'},{'go':None},[])]),
'the second follows from the first':('fn f@(x: u8) -> u8 { #let p = x + u8(50); let q = x + u8(20); if (p < q) { p } else { q } }\n','f@(a)',[('f',{'parameter'},{'x'},{'go':None},[])]),
'the first follows from the second':('fn f@(x: u8) -> u8 { #let p = x + u8(20); #let q = x + u8(50); if (p < q) { p } else { q } }\n','f@(a)',[('f',{'parameter'},{'x'},{'go':None},[]),('f',{'parameter'},{'x'},{'go':None},['x <= u8(235)'])]),
'handed on through two':('fn low@(x: u8) -> u8 { #x + u8(60) }\nfn mid@(y: u8) -> u8 { low@(y) }\nfn g@(a: u8) -> u8 { mid@(a % u8(9)) }\nfn h@(a: u8) -> u8 { mid@(a) }\n','g@(a) / u8(2) + h@(a) / u8(4)',[('low',{'parameter'},{'x'},{'mid':False},[])]),
'one function calls twice':('fn f@(x: u8) -> u8 { '+AT('x')+' }\nfn g@(a: u8) -> u8 { let p = f@(a % u8(8)); let q = f@(a % u8(9)); if (p < q) { p } else { q } }\n','g@(a)',[('f',{'parameter'},{'x'},{'g':'both'},[])]),
'the end of a span':('fn f@(s: span<read,u8>, n: usize) -> usize { #let r = subspan(s, n, usize(2)); len(r) }\nfn g@(a: u8) -> u8 { let z = Array<u8,4>{u8(1), a, a, a}; u8(loan_read(z) { |r| f@(array_span(r), usize(a % u8(3))) } % usize(200)) }\n','g@(a)',[('f',{'parameter'},{'n','s'},{'g':None},[])]),
'a length of a heap array':('fn f@(h: span<read,u8>, i: usize) -> u8 { #read(element(h, i)) }\nfn g@(a: u8) -> u8 { match try_heap_array<u8>(usize(4)) { None => { u8(0) }, Some(h) => { let v = loan_read(h) { |r| f@(array_span(r), usize(a % u8(4))) }; release_heap(h); v }, } }\n','g@(a)',[('f',{'parameter'},{'i'},{'g':None},[])]),
'a loop goes one too far':('fn f@(s: span<read,u8>) -> u8 { loop (i = usize(0), m = u8(0)) { if (i <= len(s)) { #let v = read(element(s, i)); continue(i + usize(1), if (m < v) { v } else { m }); } else { break m; } } }\nfn g@(a: u8) -> u8 { let z = Array<u8,2>{u8(1), a}; loan_read(z) { |r| f@(array_span(r)) } }\n','g@(a)',[('f',{'loop'},{'i'},{'g':None},['i <= len(s)'])]),
'a difference of two parameters':('fn f@(x: u8, y: u8) -> u8 { if (x < y) { u8(0) } else { #{ x - y } + u8(90) } }\n','f@(a, b)',[('f',{'parameter'},{'x','y'},{'go':None},[])]),
'the name of an arm that is over':('fn f@(n: u8, k: u8) -> u8 { let m = if (k < u8(9)) { let n = k / u8(2); n } else { u8(1) }; #let r = n + u8(100); if (m < r) { m } else { r } }\n','f@(a, b)',[('f',{'parameter'},{'n'},{'go':None},[])]),
'the name of a match arm that is over':('fn f@(n: u8, o: Option<u8>) -> u8 { let m = match o { Some(n) => { n }, None => { u8(1) }, }; #let r = n + u8(100); if (m < r) { m } else { r } }\n','f@(a, Option<u8>::Some(b))',[('f',{'parameter'},{'n'},{'go':None},[])]),
'the name of a loop that is over':('fn f@(n: u8, k: u8) -> u8 { let m = loop (i = u8(0), n = k) { if (i < u8(3)) { continue(i + u8(1), n / u8(2)); } else { break n; } }; #let r = n + u8(100); if (m < r) { m } else { r } }\n','f@(a, b)',[('f',{'parameter'},{'n'},{'go':None},[])]),
'the name of a loan that is over':('fn f@(n: u8, k: u8) -> u8 { let z = k; let m = loan_read(z) { |q| let n = read(q); n }; #let r = n + u8(100); if (m < r) { m } else { r } }\n','f@(a, b)',[('f',{'parameter'},{'n'},{'go':None},[])]),
'the same name in the arm before':('fn f@(c: bool, k: u8, j: u8) -> u8 { if (c) { let n = k / u8(2); n } else { let n = j; #n + u8(100) } }\n','f@(a < b, a, b)',[('f',{'parameter'},{'j'},{'go':None},[])]),
'the same name in another function':('fn o@(n: u8) -> u8 { let x = n / u8(2); x }\nfn f@(x: u8, n: u8) -> u8 { #x + n }\nfn g@(a: u8) -> u8 { f@(o@(a), u8(100)) }\n','g@(a)',[('f',{'parameter'},{'x','n'},{'g':True},[])]),
'an argument before it writes':(B+'fn f@(n: ref<write,u8>, a: u8, x: u8) -> u8 { store(n, u8(1)); two@(bump@(n, x), «read(n) + u8(1)») }\n'+GO,'g@(a, b)',[('f',{'memory'},None,{'g':None},[])]),
'an argument after it writes':(B+'fn f@(n: ref<write,u8>, a: u8, x: u8) -> u8 { store(n, a); two@(«read(n) + u8(1)», bump@(n, x)) }\n'+GO,'g@(a, b)',[('f',{'memory','parameter'},None,{'g':None},[])]),
'the callee writes before it adds':('fn f@(n: ref<write,u8>, a: u8, x: u8) -> u8 { store(n, x); «a + read(n)» }\nfn g@(b: u8) -> u8 { let z = u8(1); loan_write(z) { |w| f@(w, u8(100), b) } }\n','g@(b)',[('f',{'memory','parameter'},None,{'g':False},[])]),
'the callee writes what always fails':('fn f@(n: ref<write,u8>, a: u8) -> u8 { if (a < u8(100)) { u8(0) } else { store(n, u8(200)); «a + read(n)» } }\nfn g@(b: u8) -> u8 { let z = u8(1); loan_write(z) { |w| f@(w, b) } }\nfn h@(b: u8) -> u8 { let z = u8(1); loan_write(z) { |w| f@(w, b / u8(4)) } }\n','g@(b) / u8(2) + h@(a) / u8(2)',[('f',{'memory','parameter'},None,{'g':False,'h':True},['u8(100) <= a'])]),
'the caller writes in the argument before':(B+'fn low@(y: u8) -> u8 { #y + u8(100) }\nfn g@(n: ref<write,u8>, x: u8) -> u8 { store(n, u8(1)); two@(bump@(n, x), low@(read(n))) }\nfn h@(a: u8) -> u8 { let z = u8(0); loan_write(z) { |w| g@(w, a) } }\n','h@(a)',[('low',{'parameter'},{'y'},{'g':False},[])]),
'the caller writes in the argument after':(B+'fn low@(y: u8, k: u8) -> u8 { #y + u8(100) }\nfn g@(n: ref<write,u8>, x: u8) -> u8 { store(n, u8(1)); low@(read(n), bump@(n, x)) }\nfn h@(a: u8) -> u8 { let z = u8(0); loan_write(z) { |w| g@(w, a) } }\n','h@(a)',[('low',{'parameter'},{'y'},{'g':True},[])]),
'the caller writes in one argument of the same call':(B+'fn low@(k: u8, y: u8) -> u8 { #y + u8(100) }\nfn g@(n: ref<write,u8>, x: u8) -> u8 { store(n, u8(1)); low@(bump@(n, x), read(n)) }\nfn h@(a: u8) -> u8 { let z = u8(0); loan_write(z) { |w| g@(w, a) } }\n','h@(a)',[('low',{'parameter'},{'y'},{'g':False},[])]),
'arms meet, then it writes':('fn f@(n: ref<write,u8>, a: u8, x: u8) -> u8 { store(n, u8(1)); let k = if (a < u8(9)) { u8(100) } else { u8(50) }; store(n, x); «k + read(n)» }\n'+GO,'g@(a, b)',[('f',{'memory','join'},None,{'g':None},[])]),
'read, written, then used':('fn f@(n: ref<write,u8>, a: u8, x: u8) -> u8 { store(n, a); let i = read(n); store(n, u8(2)); '+'#i + u8(100)'+' }\n'+GO,'g@(a, b)',[('f',{'memory','parameter'},None,{'g':None},[])]),
'a check of the memory, then it writes':('fn f@(n: ref<write,u8>, a: u8, x: u8) -> u8 { if (read(n) < u8(9)) { store(n, x); «read(n) + u8(1)» } else { a } }\n'+GO,'g@(a, b)',[('f',{'memory','parameter'},None,{'g':None},[])]),
'a name of the memory, checked, then it writes':('fn f@(n: ref<write,u8>, a: u8, x: u8) -> u8 { let i = read(n); if (i < u8(9)) { store(n, x); «i + read(n)» } else { a } }\n'+GO,'g@(a, b)',[('f',{'memory','parameter'},None,{'g':None},['i < u8(9)'])]),
'the memory turns':('fn f@(n: ref<write,u8>, a: u8, x: u8) -> u8 { store(n, u8(0)); loop (i = u8(0)) { if (i < a) { store(n, «read(n) + u8(3)»); #continue(i + u8(1)); } else { break read(n); } } }\n'.replace('#','')+GO,'g@(a, b)',[('f',{'memory','loop'},None,{'g':None},['i < a'])]),
'another reference may be the same':('fn f@(n: ref<write,u8>, m: ref<write,u8>, x: u8) -> u8 { store(n, u8(1)); store(m, x); «read(n) + u8(1)» }\nfn g@(a: u8) -> u8 { let z = u8(1); loan_write(z) { |w| f@(w, w, a) } }\n','g@(a)',[],'other'),
'a helper writes':(B+'fn f@(n: ref<write,u8>, a: u8, x: u8) -> u8 { store(n, u8(1)); let q = bump@(n, x); «read(n) + u8(1)» }\n'+GO,'g@(a, b)',[('f',{'memory','parameter','result'},None,{'g':None},[])]),
'an element is written, by a number':('fn f@(s: span<write,u8>, i: usize, x: u8) -> u8 { if (i < len(s)) { if (usize(0) < len(s)) { store(element(s, usize(0)), u8(1)); store(element(s, i), x); «read(element(s, usize(0))) + u8(1)» } else { x } } else { x } }\nfn g@(a: u8, b: u8) -> u8 { let z = Array<u8,4>{u8(1), a, a, a}; loan_write(z) { |r| f@(array_span(r), usize(a % u8(4)), b) } }\n','g@(a, b)',[('f',{'memory','parameter'},None,{'g':None},[])]),
'an element of a heap array':('fn g@(a: u8, b: u8) -> u8 { match try_heap_array<u8>(usize(4)) { None => { u8(0) }, Some(h) => { loan_write(h) { |r| store(element(array_span(r), usize(a % u8(4))), b); }; let v = loan_read(h) { |r| read(element(array_span(r), usize(1))) }; release_heap(h); #v + u8(1) }, } }\n','g@(a, b)',[('g',{'memory'},None,{},[])]),
'an index from a heap array':('fn g@(a: u8, b: u8) -> u8 { match try_heap_array<u8>(usize(4)) { None => { u8(0) }, Some(h) => { loan_write(h) { |r| store(element(array_span(r), usize(1)), b); }; let v = loan_read(h) { |r| let k = usize(read(element(array_span(r), usize(1)))); #read(element(array_span(r), k)) }; release_heap(h); v }, } }\n','g@(a, b)',[('g',{'memory'},None,{},[])]),
'right of &&':('fn low@(x: u8) -> u8 { #x + u8(100) }\nfn g@(x: u8) -> u8 { if (x < u8(8) && low@(x) > u8(1)) { x } else { u8(0) } }\n','g@(a)',[('low',{'parameter'},{'x'},{'g':True},[])]),
'right of ||':('fn low@(x: u8) -> u8 { #x + u8(100) }\nfn g@(x: u8) -> u8 { if (x > u8(8) || low@(x) > u8(1)) { x } else { u8(0) } }\n','g@(a)',[('low',{'parameter'},{'x'},{'g':True},[])]),
'right of &&, the site':('fn f@(x: u8, y: u8) -> u8 { if (x < u8(8) && «y + x» > u8(1)) { x } else { u8(0) } }\n','f@(a, b)',[],'other'),
'an assert of the author before':('fn f@(x: u8, y: u8) -> u8 { assert(x <= u8(200)); let p = x + u8(50); assert(y <= u8(200)); #p + y }\n','f@(a % u8(99), b % u8(99))',[('f',{'parameter','result','unknown'},None,{},['y <= u8(200)'])]),
'nothing lacks (control)':('fn f@(x: u8) -> u8 { if (x < u8(8)) { '+AT('x').replace('#','')+' } else { u8(0) } }\n','f@(a)',[]),
'a fault of another kind':('struct Box@ { h: HeapArray<u8> }\nfn f@(a: u8) -> u8 { match try_heap_array<u8>(usize(4)) { None => { u8(0) }, Some(h) => { a }, } }\n','f@(a)',[],'other'),
'a fault of types':('fn f@(a: u8) -> u8 { let k = usize(a); k }\n','f@(a)',[],'other')}
MARK=re.compile('[#«»]')
def build(seed):
    r=random.Random(f'left {seed}'); names=r.sample(list(PIECE),r.choice([1,1,2,2,3,4])); t='unchecked extern(c) fn from_c(x: u8) -> u8;\nunchecked extern(c) fn mark(k: usize) -> unit;\n'; S=[]; e=[]; other=False
    for i,n in enumerate(names):
        p=PIECE[n]; t+=(p[0] if p[2] else MARK.sub('',p[0])).replace('@',str(i)).replace(f'r{i}b',f'r@b'); e.append(p[1].replace('@',str(i))); other|=len(p)>3
        for f,w,o,c,k in p[2]: S.append(dict(piece=n,f=f'{f}{i}',where=w,whose=o and {x.replace('@',str(i)) for x in o},callers={x if x=='go' else f'{x}{i}':v for x,v in c.items()},must=k))
    t+='export(c) fn go(a: u8, b: u8) -> u8 { '+' '.join(f'let e{i} = {x};' for i,x in enumerate(e))+' e0 }\n'; return names,t,S,other
def sh(*c,d=None): return subprocess.run(list(map(str,c)),cwd=d,capture_output=True,text=True,timeout=300)
def one(seed):
    names,t,S,other=build(seed); B=[]; n=collections.Counter(programs=1)
    M=[(m.start()-i,m[0]) for i,m in enumerate(MARK.finditer(t))]; clean=MARK.sub('',t); at=[x for x,c in M if c!='»']; end=[next((y for y,d in M[i:] if d=='»'),None) if c=='«' else None for i,(x,c) in enumerate(M) if c!='»']   # offsets in the clean text
    line=[0]+[m.end() for m in re.finditer('\n',clean)]; off=lambda s:line[int(s.split(':')[0])-1]+int(s.split(':')[1])-1; fn=lambda o:re.findall(r'\bfn (\w+)\(',clean[:o+1])[-1]
    with tempfile.TemporaryDirectory() as d:
        open(d+'/a.nl','w').write(clean); c=sh(K,'--check',d+'/a.nl'); q=sh(sys.executable,TOOL,K,d+'/a.nl','--json')
        if c.returncode not in(0,3) or not other and not re.search(r'PRECISION|BOUNDS|^$',c.stderr): return seed,names,[('GENERATOR',c.stderr[:200])],n
        if q.returncode!=c.returncode: B.append(('exit',q.returncode,c.returncode,q.stderr[-200:]))
        try: J=json.loads(q.stdout)
        except ValueError: return seed,names,B+[('no answer',(q.stdout+q.stderr)[-300:])],n
        if J['accepted']!=(c.returncode==0): B.append(('exit','accepted told',J['accepted']))
        F=J.get('failures',[])
        if 'SPOIL' in os.environ:   # is this file able to see it? 1 a bound one tighter, 2 a site kept back, 3 a caller the other way round
            for f in F:
                if os.environ['SPOIL']=='1': f['known']=[re.sub(r'<= (u8|usize)\((\d+)\)$',lambda m:f'<= {m[1]}({int(m[2])-1})',k) for k in f['known'] or []]
                if os.environ['SPOIL']=='3': f['breaks']['callers']=[[x,y,not z if z is not None else z] for x,y,z in f['breaks'].get('callers') or []]
            if os.environ['SPOIL']=='2': F=F[:-1]
        used=[None]*len(S); n['failures']+=len(F); n['complete']+=bool(J.get('complete')); n['refused']+=c.returncode!=0
        for f in F:
            o=off(f['at']); cand=[i for i,x in enumerate(at) if x<=o and fn(x)==fn(o)==f['function']]
            i=cand[-1] if cand else None
            if i is None or used[i] is not None: B.append(('count','told and not lacking' if i is None else 'told twice',f['function'],f['operation'],f['condition'])); continue
            used[i]=f
        lacking=[S[i]['piece'] for i in range(len(S)) if used[i] is None]
        if J.get('complete') and lacking: B.append(('count','told as all, and not told',lacking))
        if J.get('complete') and other: B.append(('count','told as all, and there is a fault of another kind'))
        if not J.get('complete') and not other and c.returncode: n['at least, where all was possible']+=1; B.append(('at least',[x for x in names],f'{len(F)} of {len(S)}',lacking))
        E=[]; facts=[]
        for i,f in enumerate(used):
            if not f: continue
            s=S[i]; b=f['breaks']; n['places']+=1
            if b['where']=='unknown': n['place told as not known']+=1
            elif b['where'] not in s['where'] or s['whose'] and b.get('whose') not in s['whose']: B.append(('place',s['piece'],b['where'],b.get('whose'),'instead of',sorted(s['where']),sorted(s['whose'] or [])))
            got=collections.defaultdict(list); [got[x[0]].append(x[2]) for x in b.get('callers') or []]
            for g,v in s['callers'].items():
                if b['where']!='parameter': continue
                n['callers']+=1
                if g in got and None in got[g]: n['callers that the tool could not ask'+('' if v is None or other else ', where the answer is fixed')]+=1; continue
                if g not in got: B.append(('callers','not told',s['piece'],g,dict(got)))
                elif v=='both': (sorted(map(str,got[g]))!=['False','True']) and B.append(('callers',s['piece'],g,got[g],'instead of one each'))
                elif v is True and False in got[g]: B.append(('callers',s['piece'],g,'holds, and is told as failing'))
                elif v is False and True in got[g]: B.append(('callers','LIE',s['piece'],g,'fails, and is told as holding'))
            for k in s['must']:
                if f['known'] is None: n['must, not asked']+=1; continue
                n['must']+=1; x=re.sub(r'(\w+) < (\w+)\((\d+)\)',lambda m:f'{m[1]} <= {m[2]}({int(m[3])-1})',k)
                if k not in (f['known'] or []) and x not in (f['known'] or []): B.append(('omitted',s['piece'],k,f['known']))
            z=''.join(f'if ({k}) {{ unit }} else {{ mark(usize({len(facts)+j})) }}; ' for j,k in enumerate(f['known'] or [])); facts+=[(s['piece'],k) for k in f['known'] or []]
            E.append((at[i],end[i],z,next((re.sub(r'^\{ (.*) part \}$',r'\1',x['text'].split('：')[-1]).replace('part',f'part{i}x')+' ' for x in f['next'] if x['kind']=='assert'),''.join(f'assert({k}); ' for k in f['condition']))))
        def put(facts_too):
            x=clean
            for o,e,z,a in sorted(E,key=lambda y:y[0],reverse=True): b=(z if facts_too else '')+a; x=x[:o]+(b+x[o:] if e is None else '{ '+b+x[o:e]+' }'+x[e:])
            return x
        if F and not other:
            open(d+'/b.nl','w').write(put(0)); q=sh(K,'--check',d+'/b.nl'); n['own asserts accepted']+=q.returncode==0
            if (q.returncode==0)!=bool(J['complete']): B.append(('count','complete' if J['complete'] else 'not complete',"with its conditions at this file's places",re.sub(r'\S*/b.nl:\S*','',q.stderr[:200])))
            n['facts told']+=len(facts)
            if q.returncode==0:
                open(d+'/c.nl','w').write(put(1)); open(d+'/x.h','w').write('#include <stdint.h>\n#include <stddef.h>\nuint8_t from_c(uint8_t x); void mark(size_t k);\n'); q=sh(K,'--emit-c-library','l','c.nl','--c-header','x.h',d=d)
                if q.returncode: B.append(('facts not run',q.stderr[:200]))
                else:
                    open(d+'/m.c','w').write('#include <stdio.h>\n#include <signal.h>\n#include <setjmp.h>\n#include "l.h"\nstatic sigjmp_buf j; static long bad[99]; static int ok; void mark(size_t k){bad[k]++;} uint8_t from_c(uint8_t x){return (uint8_t)(x*7+3);} static void h(int s){siglongjmp(j,1);}\nint main(void){signal(SIGABRT,h);signal(SIGILL,h);signal(SIGTRAP,h);freopen("/dev/null","w",stderr);for(volatile int a=0;a<256;a++)for(volatile int b=0;b<256;b+=5)if(!sigsetjmp(j,1)){go(a,b);ok++;}printf("%d",ok);for(int i=0;i<99;i++)if(bad[i])printf(" %d",i);return 0;}\n')
                    q=sh('sh','-c','gcc -std=gnu17 -O1 -w m.c l*.c -o m && ./m',d=d)
                    if q.returncode: B.append(('facts not run',q.stderr[:200]))
                    else:
                        o=q.stdout.split(); n['facts run']+=len(facts); n['runs that end']+=int(o[0]); [B.append(('LIE',*facts[int(x)])) for x in o[1:]]
    return seed,names,B,n
if __name__=='__main__':
    K,TOOL=map(os.path.abspath,sys.argv[1:3]); s,n=map(int,sys.argv[3:5]); X=list(ThreadPoolExecutor(4).map(one,range(s,s+n))); N=collections.Counter(); [N.update(x[3]) for x in X]; print(dict(N))
    C=collections.Counter(); ex={}
    for seed,names,B,_ in X:
        for b in B: k=' | '.join(str(y) for y in b)[:330]; C[k]+=1; ex.setdefault(k,seed)
    print('kinds',collections.Counter(b[0] for x in X for b in x[2])); [print(v,k,f'(seed {ex[k]})') for k,v in C.most_common(60 if '-v' in sys.argv else 25)]
