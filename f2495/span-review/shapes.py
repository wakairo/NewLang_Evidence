import subprocess,sys,re
B=sys.argv[1] if len(sys.argv)>1 else '/tmp/b5/newlangc'
SEE='fn see(x: u8) -> unit { unit }\n'
def P(fns,main): return SEE+fns+'\nfn main() -> unit {\n'+main+'\n unit }\n'
A2='let a = Array<usize,4>{usize(0),usize(0),usize(0),usize(0)}; let b = Array<usize,4>{usize(0),usize(0),usize(0),usize(0)};'
# reading u through index 99 needs value of r to be still 1
def two(body,call,params='r: ref<write,usize>, s: span<write,usize>'):
    return f'fn g({params}, t: span<read,u8>) -> unit {{ if (usize(4) <= len(t)) {{ unit }} else {{ return unit; }}; {body} }}'
T='let u = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)};'
C={}
def pair(n,fns,main,x='b',y='a'):
    C[n+'/ok']=P(fns,main.replace('@',x)); C[n+'/bad']=P(fns,main.replace('@',y))
two_el='fn g(r: ref<write,usize>, q: ref<write,usize>, t: ref<read,Array<u8,4>>) -> unit { store(r, usize(1)); store(q, usize(99)); see(read(element(array_span(t), read(r)))) }'
pair('el-el',two_el,A2+T+'loan_read(u) { |t| loan_write(a) { |p| loan_write(b) { |z| g(element(array_span(p), usize(0)), element(array_span(@), usize(0)), t) } } };','z','p')
# unknown indices i, j chosen by the caller
f2=two_el+'\nfn h(s: span<write,usize>, i: usize, j: usize, t: ref<read,Array<u8,4>>) -> unit { if (i < len(s)) { if (j < len(s)) { g(element(s, i), element(s, j), t) } else { unit } } else { unit } }'
pair('el-el-unknown',f2,A2+T+'loan_read(u) { |t| loan_write(a) { |p| h(array_span(p), usize(1), usize(@), t) } };','2','1')
one='fn g(r: ref<write,usize>, s: span<write,usize>, t: ref<read,Array<u8,4>>) -> unit { store(r, usize(1)); if (usize(0) < len(s)) { store(element(s, usize(0)), usize(99)) } else { unit }; see(read(element(array_span(t), read(r)))) }'
pair('el-span-plural',one+'\nfn h(s: span<write,usize>, w: span<write,usize>, i: usize, t: ref<read,Array<u8,4>>) -> unit { if (i < len(s)) { g(element(s, i), w, t) } else { unit } }',A2+T+'loan_read(u) { |t| loan_write(a) { |p| loan_write(b) { |z| h(array_span(p), array_span(@), usize(0), t) } } };','z','p')
opt='fn g(r: ref<write,Array<usize,4>>, o: Option<span<write,usize>>, t: ref<read,Array<u8,4>>) -> unit { store(element(array_span(r), usize(0)), usize(1)); match o { None => { unit }, Some(s) => { if (usize(0) < len(s)) { store(element(s, usize(0)), usize(99)) } else { unit } }, }; see(read(element(array_span(t), read(element(array_span(r), usize(0)))))) }'
for nm,ex in {'opt-if':'if (c) { Option<span<write,usize>>::Some(w) } else { Option<span<write,usize>>::None }','opt-ifn':'if (c) { Option<span<write,usize>>::None } else { Option<span<write,usize>>::Some(w) }','opt-block':'{ Option<span<write,usize>>::Some(w) }','opt-match':'match m { None => { Option<span<write,usize>>::None }, Some(k) => { Option<span<write,usize>>::Some(w) }, }','opt-loop':'loop (i = usize(0)) { break Option<span<write,usize>>::Some(w); }'}.items():
    pair(nm,opt+f'\nfn h(r: ref<write,Array<usize,4>>, w: span<write,usize>, c: bool, m: Option<usize>, t: ref<read,Array<u8,4>>) -> unit {{ g(r, {ex}, t) }}',A2+T+f'loan_read(u) {{ |t| loan_write(a) {{ |p| loan_write(b) {{ |z| h(p, array_span(@), {"false" if nm=="opt-ifn" else "true"}, Option<usize>::Some(usize(1)), t) }} }} }};','z','p')
    pair(nm+'-direct',opt,A2+T+f'let c = {"false" if nm=="opt-ifn" else "true"}; let m = Option<usize>::Some(usize(1)); loan_read(u) {{ |t| loan_write(a) {{ |p| loan_write(b) {{ |z| g(p, {ex.replace("w)","array_span(@))")}, t) }} }} }};','z','p')
pair('opt-let',opt,A2+T+'loan_read(u) { |t| loan_write(a) { |p| loan_write(b) { |z| let o = Option<span<write,usize>>::Some(array_span(@)); g(p, o, t) } } };','z','p')
# field Array of a struct against a span over it
S='struct S { a: usize, z: usize }\n'
pair('struct-field',S+'fn g(s: span<write,S>, q: span<write,S>, t: ref<read,Array<u8,4>>) -> unit { if (usize(0) < len(s)) { if (usize(0) < len(q)) { store(element(s, usize(0)), S { a: usize(1), z: usize(0) }); store(element(q, usize(0)), S { a: usize(99), z: usize(0) }); let v = read(element(s, usize(0))); see(read(element(array_span(t), v@a))) } else { unit } } else { unit } }',
 'let a = Array<S,2>{S { a: usize(0), z: usize(0) },S { a: usize(0), z: usize(0) }}; let b = Array<S,2>{S { a: usize(0), z: usize(0) },S { a: usize(0), z: usize(0) }};'+T+'loan_read(u) { |t| loan_write(a) { |p| loan_write(b) { |z| g(array_span(p), array_span(@), t) } } };','z','p')
R='let a = Array<Array<usize,2>,2>{Array<usize,2>{usize(0),usize(0)},Array<usize,2>{usize(0),usize(0)}}; let b = Array<Array<usize,2>,2>{Array<usize,2>{usize(0),usize(0)},Array<usize,2>{usize(0),usize(0)}};'
row='fn g(m: span<read,Array<usize,2>>, s: span<write,usize>, t: ref<read,Array<u8,4>>) -> unit { if (usize(0) < len(m)) { if (usize(0) < len(s)) { let e = element(array_span(element(m, usize(0))), usize(0)); let i = read(e); if (i < usize(4)) { store(element(s, usize(0)), usize(99)); see(read(element(array_span(t), %s))) } else { unit } } else { unit } } else { unit } }'
for nm,k in {'row-new':'read(element(array_span(element(m, usize(0))), usize(0)))','row-same':'read(e)'}.items():
    pair(nm,row%k,R+T+'loan_read(u) { |t| loan_write(a) { |p| loan_write(b) { |z| g(array_span(p), array_span(element(array_span(@), usize(0))), t) } } };','z','p')
# length: the guard is one short, on the other span, before a rebinding
L='let a = Array<u8,3>{u8(1),u8(2),u8(3)}; let b = Array<u8,9>{u8(1),u8(2),u8(3),u8(1),u8(2),u8(3),u8(1),u8(2),u8(3)};'
def ln(n,ok,bad,params='s: span<read,u8>, w: span<read,u8>, i: usize',args='array_span(p), array_span(z), usize(5)'):
    for k,b in(('ok',ok),('bad',bad)): C[f'{n}/{k}']=P(f'fn g({params}) -> unit {{ {b} }}',L+f'loan_read(a) {{ |p| loan_read(b) {{ |z| g({args}) }} }};')
ln('other-len','if (i < len(s)) { see(read(element(s, i))) } else { unit }','if (i < len(w)) { see(read(element(s, i))) } else { unit }')
ln('short','if (usize(6) <= len(s)) { see(read(element(s, usize(5)))) } else { unit }','if (usize(3) <= len(s)) { see(read(element(s, usize(3)))) } else { unit }')
ln('skip-arm','if (usize(9) <= len(s)) { let q = subspan(s, usize(4), usize(5)); see(read(element(q, usize(4)))) } else { unit }','if (usize(3) <= len(s)) { let q = subspan(s, usize(4), usize(0)); unit } else { unit }')
ln('skip-carry','let n = if (usize(9) <= len(s)) { usize(8) } else { usize(0) }; if (n < len(s)) { see(read(element(s, n))) } else { unit }','let n = if (usize(9) <= len(s)) { let q = subspan(s, usize(8), usize(1)); usize(8) } else { usize(8) }; see(read(element(s, n)))')
ln('opt-two','match o { None => { unit }, Some(s) => { match v { None => { unit }, Some(w) => { if (i < len(s)) { see(read(element(s, i))) } else { unit } }, } }, }','match o { None => { unit }, Some(s) => { match v { None => { unit }, Some(w) => { if (i < len(w)) { see(read(element(s, i))) } else { unit } }, } }, }','o: Option<span<read,u8>>, v: Option<span<read,u8>>, i: usize','Option<span<read,u8>>::Some(array_span(p)), Option<span<read,u8>>::Some(array_span(z)), usize(5)')
ln('opt-none','match o { None => { see(u8(0)) }, Some(s) => { if (i < len(s)) { see(read(element(s, i))) } else { unit } }, }','match o { None => { see(u8(0)) }, Some(s) => { see(read(element(s, i))) }, }','o: Option<span<read,u8>>, i: usize','Option<span<read,u8>>::None, usize(5)')
ln('sub-pass','if (usize(2) <= len(s)) { let q = subspan(s, usize(1), usize(1)); if (usize(0) < len(q)) { see(read(element(q, usize(0)))) } else { unit } } else { unit }','if (usize(2) <= len(s)) { let q = subspan(s, usize(1), usize(1)); if (i < len(s)) { see(read(element(q, i))) } else { unit } } else { unit }')
if __name__=='__main__':
    pat=sys.argv[2] if len(sys.argv)>2 else '.'
    for n,s in C.items():
        if not re.search(pat,n): continue
        open(f'{n.replace("/","_")}.nl','w').write(s)
        q=subprocess.run([B,'--check',f'{n.replace("/","_")}.nl'],capture_output=True,text=True); d=(q.stdout+q.stderr)
        r='OK' if q.returncode==0 else f'rc{q.returncode} '+(':'.join(d.split(':')[1:3])+' '+d[d.find('['):])[:120].replace('\n',' ')
        if q.returncode==0:
            c=n.replace('/','_'); e=subprocess.run([B,'--emit-c17-to',c+'.c',c+'.nl'],capture_output=True,text=True)
            if e.returncode: r+=' EMIT '+e.stderr[:120]
            else:
                g=subprocess.run(['gcc-14','-std=c17','-w','-O0','-fsanitize=address,undefined',c+'.c','-o',c+'.x'],capture_output=True,text=True); r+=' cc-FAIL '+g.stderr[:120] if g.returncode else ' native '+('ok' if subprocess.run(['./'+c+'.x'],capture_output=True).returncode==0 else 'STOPS')
        print(n,'|',r)
