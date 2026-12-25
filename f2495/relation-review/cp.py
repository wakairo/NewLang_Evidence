import subprocess,sys
H='struct R { m: usize, l: usize, o: usize }\nstruct O { x: R, k: usize }\nsum W { L(R), N(usize) }\n'
def P(b,use='l'): return H+f'''fn f(a: ref<read,Array<u8,8>>, off: usize, i: usize, w: usize, c: bool) -> u8 {{ let s = array_span(a);
 if (off <= usize(8)) {{ {b} if (i < {use}) {{ read(element(s, off + i)) }} else {{ u8(0) }} }} else {{ u8(0) }} }}
fn main() -> unit {{ unit }}
'''
R='R { m: %s, l: %s, o: %s }'; G='usize(8) - off'
good=R%('w',G,'w'); T='let R { m, l, o } = %s; '
w=lambda p,v:f'loan_write({p}) {{ |z| store(z, {v}) }}; '
C={}
def pair(n,ok,bad): C[n+'/ok']=ok; C[n+'/bad']=bad
# t is a copy of b. Writing one side must not reach the other, and a stale value must not stand for the new one.
pair('copy-then-write-copy',P(f'let b = {good}; let t = b; '+w('t@l','w')+T%'b'),P(f'let b = {good}; let t = b; '+w('t@l','w')+T%'t'))
pair('copy-then-write-src',P(f'let b = {good}; let t = b; '+w('b@l','w')+T%'t'),P(f'let b = {good}; let t = b; '+w('b@l','w')+T%'b'))
bad=R%('w','w','w')
pair('src-becomes-good',P(f'let b = {bad}; let t = b; let g = {G}; '+w('b@l','g')+'let d = b; '+T%'d'),P(f'let b = {bad}; let t = b; let g = {G}; '+w('b@l','g')+T%'t'))
pair('src-becomes-good2',P(f'let b = {bad}; let g = {G}; '+w('b@l','g')+'let t = b; '+T%'t'),P(f'let b = {bad}; let t = b; let u = t; let g = {G}; '+w('b@l','g')+T%'u'))
pair('copy-becomes-good',P(f'let b = {bad}; let t = b; let g = {G}; '+w('t@l','g')+T%'t'),P(f'let b = {bad}; let t = b; let g = {G}; '+w('t@l','g')+T%'b'))
pair('whole-replaced',P(f'let b = {good}; let t = b; '+w('b',bad)+T%'t'),P(f'let b = {bad}; let t = b; '+w('b',good)+T%'t'))
pair('whole-replaced2',P(f'let b = {bad}; '+w('b',good)+'let t = b; '+T%'t'),P(f'let b = {good}; '+w('b',bad)+'let t = b; '+T%'t'))
pair('swap-order',P(f'let b = {R%(G,"w","w")}; let R {{ m, l, o }} = b; let l = m; '.replace('let l = m','let n = m'),'n'),P(f'let b = {R%(G,"w","w")}; let t = b; '+T%'t'))
OO=lambda r,k:f'O {{ x: {r}, k: {k} }}'
pair('nested-write',P(f'let b = {OO(good,"w")}; let t = b; '+w('b@x@l','w')+'let O { x, k } = t; '+T%'x'),P(f'let b = {OO(bad,"w")}; let t = b; let g = {G}; '+w('b@x@l','g')+'let O { x, k } = t; '+T%'x'))
pair('nested-inner-replaced',P(f'let b = {OO(good,"w")}; let t = b; '+w('b@x',bad)+'let O { x, k } = t; '+T%'x'),P(f'let b = {OO(bad,"w")}; let t = b; '+w('b@x',good)+'let O { x, k } = t; '+T%'x'))
pair('nested-offset',P(f'let b = {OO(good,"w")}; let t = b; let O {{ x, k }} = t; '+T%'x'),P(f'let b = {OO(bad,G)}; let t = b; let O {{ x, k }} = t; '+T%'x'))
pair('nested-last',P(f'let b = {OO(bad,G)}; let t = b; let O {{ x, k }} = t; ','k'),P(f'let b = {OO(R%("w","w",G),"w")}; let t = b; let O {{ x, k }} = t; ','k'))
pair('arm-write',P(f'let b = {good}; let t = b; if (c) {{ {w("b@l","w")}unit }} else {{ unit }}; '+T%'t'),P(f'let b = {bad}; let t = b; let g = {G}; if (c) {{ {w("b@l","g")}unit }} else {{ unit }}; '+T%'t'))
pair('arm-write2',P(f'let b = {good}; if (c) {{ {w("b@o","w")}unit }} else {{ unit }}; let t = b; '+T%'t'),P(f'let b = {good}; if (c) {{ {w("b@l","w")}unit }} else {{ unit }}; let t = b; '+T%'t'))
pair('arm-copy',P(f'let b = {good}; let t = if (c) {{ b }} else {{ b }}; '+T%'t'),P(f'let b = {good}; let d = {bad}; let t = if (c) {{ b }} else {{ d }}; '+T%'t'))
pair('loop-write',P(f'let b = {good}; let t = b; loop (j = usize(0)) {{ if (j < i) {{ {w("b@l","w")}continue(j + usize(1)); }} else {{ break unit; }} }}; '+T%'t'),P(f'let b = {bad}; let t = b; let g = {G}; loop (j = usize(0)) {{ if (j < i) {{ {w("b@l","g")}continue(j + usize(1)); }} else {{ break unit; }} }}; '+T%'t'))
CALL='fn put(z: ref<write,R>, v: usize) -> unit { store(z, R { m: v, l: v, o: v }) }\nfn thru(r: R) -> R { r }\nfn ren(r: R) -> R { let R { m, l, o } = r; R { m: l, l: m, o: o } }\n'
def Q(b,use='l'): return P(b,use).replace('fn f(',CALL+'fn f(',1)
pair('call-write',Q(f'let b = {good}; let t = b; loan_write(b) {{ |z| put(z, w) }}; '+T%'t'),Q(f'let b = {bad}; let t = b; let g = {G}; loan_write(b) {{ |z| put(z, g) }}; '+T%'t'))
pair('call-thru',Q(f'let b = {good}; let t = thru(b); '+T%'t'),Q(f'let b = {good}; let t = ren(b); '+T%'t'))
pair('call-after',Q(f'let b = {good}; let t = thru(b); '+w('b@l','w')+T%'t'),Q(f'let b = {bad}; let t = thru(b); let g = {G}; '+w('b@l','g')+T%'t'))
S='let l = match %s { L(r) => { let R { m, l, o } = r; l }, N(n) => { usize(0) }, }; '
pair('sum',P(f'let b = {good}; let y = W::L(b); let q = y; '+S%'q'),P(f'let b = {bad}; let y = W::L(b); let q = y; let g = {G}; '+w('b@l','g')+S%'q'))
pair('sum-replaced',P(f'let b = {good}; let y = W::L(b); let q = y; '+w('y','W::N(w)')+S%'q'),P(f'let b = {bad}; let d = {good}; let y = W::L(b); let q = y; '+w('y','W::L(d)')+S%'q'))
pair('scalar',P(f'let g = {G}; let l = g; '+w('g','w')),P(f'let g = w; let l = g; let h = {G}; '+w('g','h')))
pair('scalar-new',P(f'let g = w; let h = {G}; '+w('g','h')+'let l = g; '),P(f'let g = {G}; '+w('g','w')+'let l = g; '))
def wrapwit(s): return s
if __name__=='__main__':
    for n,s in C.items():
        r=[]
        for k in sys.argv[1:]:
            q=subprocess.run([k,'--check','/dev/stdin'],input=s,capture_output=True,text=True); t=q.stdout+q.stderr
            r.append('OK' if q.returncode==0 else 'CRASH' if q.returncode<0 else t[t.find('['):][:70].replace('\n',' '))
        print(('!!! ' if n.endswith('/bad') and 'OK' in r else ''),n,'|',' || '.join(r))
