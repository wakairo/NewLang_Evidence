import subprocess,sys,shapes as a
A='let a = Array<usize,4>{usize(0),usize(0),usize(0),usize(0)}; let b = Array<usize,4>{usize(0),usize(0),usize(0),usize(0)}; let u = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)};'
W='span<write,usize>'; O=f'Option<{W}>'
wr='if (usize(0) < len({0})) {{ store(element({0}, usize(0)), usize({1})) }} else {{ unit }}'
def m(call,k='usize(0)',pre='store(element(array_span(p), usize(0)), usize(1));',src='p'): return A+f'loan_read(u) {{ |t| loan_write(a) {{ |p| loan_write(b) {{ |z| {pre} {call} let v = read(element(array_span({src}), {k})); see(read(element(array_span(t), v))) }} }} }};'
g1=f'fn g(o: {O}) -> unit {{ match o {{ None => {{ unit }}, Some(s) => {{ {wr.format("s",99)} }}, }} }}'
g2=f'fn g(o: {O}, q: {O}) -> unit {{ match o {{ None => {{ unit }}, Some(s) => {{ {wr.format("s",99)} }}, }}; match q {{ None => {{ unit }}, Some(s) => {{ {wr.format("s",99)} }}, }} }}'
some=lambda x:f'{O}::Some({x})'; N=f'{O}::None'
C={
'none/ok':(g1,m(f'g({N});')),'none/bad':(g1,m(f'g({some("array_span(p)")});')),
'none-none/ok':(g2,m(f'g({N}, {N}); g({N}, {N});')),'none-some/bad':(g2,m(f'g({N}, {some("array_span(p)")});')),'some-none/bad':(g2,m(f'g({some("array_span(p)")}, {N});')),'none-other/ok':(g2,m(f'g({N}, {some("array_span(z)")});')),
'none-pass/ok':(g1+f'\nfn h(o: {O}) -> unit {{ g(o); g(o); unit }}',m(f'h({N});')),'none-pass/bad':(g1+f'\nfn h(o: {O}) -> unit {{ g(o); g(o); unit }}',m(f'h({some("array_span(p)")});')),
'none-loop/ok':(g1,m(f'loop (i = usize(0)) {{ if (i < usize(3)) {{ g({N}); continue(i + usize(1)); }} else {{ break unit; }} }};')),
'none-loop/bad':(g1,m(f'loop (i = usize(0)) {{ if (i < usize(3)) {{ g({N}); g({some("array_span(p)")}); continue(i + usize(1)); }} else {{ break unit; }} }};')),
'none-ret/ok':(f'fn g(o: {O}) -> usize {{ match o {{ None => {{ usize(1) }}, Some(s) => {{ if (usize(0) < len(s)) {{ store(element(s, usize(0)), usize(99)); usize(2) }} else {{ usize(3) }} }}, }} }}',m(f'let n = g({N});')),
'none-early/ok':(f'fn g(o: {O}) -> unit {{ match o {{ None => {{ return unit; }}, Some(s) => {{ {wr.format("s",99)} }}, }}; unit }}',m(f'g({N});')),
'none-early/bad':(f'fn g(o: {O}) -> unit {{ match o {{ None => {{ return unit; }}, Some(s) => {{ {wr.format("s",99)} }}, }}; unit }}',m(f'g({some("array_span(p)")});')),
'none-second/ok':(f'fn g(o: {O}, s: {W}) -> unit {{ match o {{ None => {{ unit }}, Some(k) => {{ {wr.format("k",99)} }}, }}; {wr.format("s",3)} }}',m(f'g({N}, array_span(p));')),
'none-second/bad':(f'fn g(o: {O}, s: {W}) -> unit {{ match o {{ None => {{ unit }}, Some(k) => {{ {wr.format("k",9)} }}, }}; {wr.format("s",99)} }}',m(f'g({N}, array_span(p));')),
}
e=f'fn g(s: {W}) -> unit {{ {wr.format("s",99)} }}'; e3=f'fn g(s: {W}) -> unit {{ {wr.format("s",1)} }}'
C.update({
'empty/ok':(e,m('g(subspan(array_span(p), usize(4), usize(0)));',src='p')),'empty/bad':(e,m('g(subspan(array_span(p), usize(0), usize(1)));')),
'empty-other/ok':(e,m('g(subspan(array_span(z), usize(0), usize(0)));')),
# widening must not make the caller believe the write happened
'empty-believes/bad':(e3,m('g(subspan(array_span(p), usize(0), usize(0)));',pre='store(element(array_span(p), usize(0)), usize(99));')),
'one-believes/bad':(e3,A.replace('u8(4)};','u8(4)}; let w = Array<usize,1>{usize(99)};')+'loan_read(u) { |t| loan_write(w) { |p| g(subspan(array_span(p), usize(1), usize(0))); let v = read(element(array_span(p), usize(0))); see(read(element(array_span(t), v))) } };'),
'one-believes-full/bad':(e3.replace('usize(0) < len(s)','usize(1) < len(s)'),A.replace('u8(4)};','u8(4)}; let w = Array<usize,1>{usize(99)};')+'loan_read(u) { |t| loan_write(w) { |p| g(array_span(p)); let v = read(element(array_span(p), usize(0))); see(read(element(array_span(t), v))) } };'),
# the length that the caller knows is not replaced by the widened one
'empty-len/bad':(e3,A+'loan_read(u) { |t| loan_write(a) { |p| let s = subspan(array_span(p), usize(4), usize(0)); g(s); let v = read(element(s, usize(0))); unit } };'),
'empty-result/bad':(f'fn g(s: {W}) -> usize {{ if (usize(0) < len(s)) {{ usize(1) }} else {{ usize(99) }} }}',A+'loan_read(u) { |t| loan_write(a) { |p| let v = g(subspan(array_span(p), usize(4), usize(0))); see(read(element(array_span(t), v))) } };'),
'empty-result/ok':(f'fn g(s: {W}) -> usize {{ if (usize(0) < len(s)) {{ usize(1) }} else {{ usize(2) }} }}',A+'loan_read(u) { |t| loan_write(a) { |p| let v = g(subspan(array_span(p), usize(4), usize(0))); see(read(element(array_span(t), v))) } };'),
'empty-some/ok':(g1,m(f'g({some("subspan(array_span(z), usize(4), usize(0))")});')),
})
ks=sys.argv[1:]
for n,(f,mn) in C.items():
    s=a.P(f,mn); open('/tmp/w/r/c3.nl','w').write(s); r=[]
    for k in ks:
        q=subprocess.run([k,'--emit-c17-to','/tmp/w/r/c3.c','/tmp/w/r/c3.nl'],capture_output=True,text=True); t=q.stdout+q.stderr
        v='OK' if q.returncode==0 else 'CRASH' if q.returncode<0 or 'Sanitizer' in t or 'runtime error' in t else t[t.find('['):][:32]
        if v=='OK':
            subprocess.run(['gcc-14','-std=c17','-w','-O0','-fsanitize=address,undefined','/tmp/w/r/c3.c','-o','/tmp/w/r/c3.x'],check=True); v+=' run='+str(subprocess.run(['/tmp/w/r/c3.x'],capture_output=True).returncode)
        r.append(v)
    print(n,'|',r)
