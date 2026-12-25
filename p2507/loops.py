# loop relations x heap arrays: a guard that is right, and the same one broken
import subprocess,sys,itertools
P='''struct Text { data: HeapArray<u8>, used: usize }
fn see(x: u8) -> unit { unit }
fn opt(n: usize) -> Option<HeapArray<u8>> { try_heap_array<u8>(n) }
'''
A='let a = match try_heap_array<u8>(n) { None => { return unit; }, Some(x) => { x }, };'
F='release_heap(a);'
def L(b,lim='n',init=''): return f'{A} {init} loan_write(a) {{ |w| let s = array_span(w); loop (i = usize(0)) {{ if (i < {lim}) {{ {b} continue(i + usize(1)); }} else {{ break unit; }} }} }}; {F}'
G={
'fill':(L('store(element(s, i), u8(1));'),L('store(element(s, i), u8(1));','m')),
'len':(L('store(element(s, i), u8(1));','len(s)'),L('store(element(s, i), u8(1));','k')),
'behind':(L('if (i > usize(0)) { see(read(element(s, i - usize(1)))) } else { unit };'),L('see(read(element(s, i + usize(1))));')),
'found':(f'{A} let at = loan_read(a) {{ |r| let s = array_span(r); loop (i = usize(0)) {{ if (i < len(s)) {{ if (read(element(s, i)) == u8(3)) {{ break i; }} else {{ unit }}; continue(i + usize(1)); }} else {{ break i; }} }} }}; loan_read(a) {{ |r| if (at < len(array_span(r))) {{ see(read(element(array_span(r), at))) }} else {{ unit }} }}; {F}',
 f'{A} let at = loan_read(a) {{ |r| let s = array_span(r); loop (i = usize(0)) {{ if (i < len(s)) {{ if (read(element(s, i)) == u8(3)) {{ break i; }} else {{ unit }}; continue(i + usize(1)); }} else {{ break i; }} }} }}; loan_read(a) {{ |r| see(read(element(array_span(r), at))) }}; {F}'),
'field':(f'{A} let t = Text {{ data: a, used: n }}; loan_read(t) {{ |r| let s = array_span(r@data); let u = read(r@used); loop (i = usize(0)) {{ if (i < u) {{ if (i < len(s)) {{ see(read(element(s, i))) }} else {{ unit }}; continue(i + usize(1)); }} else {{ break unit; }} }} }}; let Text {{ data, used }} = t; release_heap(data);',
 f'{A} let t = Text {{ data: a, used: m }}; loan_read(t) {{ |r| let s = array_span(r@data); let u = read(r@used); loop (i = usize(0)) {{ if (i < u) {{ see(read(element(s, i))); continue(i + usize(1)); }} else {{ break unit; }} }} }}; let Text {{ data, used }} = t; release_heap(data);'),
'each':(f'loop (i = usize(0)) {{ if (i < k) {{ let a = match opt(i) {{ None => {{ break unit; }}, Some(x) => {{ x }}, }}; {F} continue(i + usize(1)); }} else {{ break unit; }} }};',
 f'loop (i = usize(0)) {{ if (i < k) {{ let a = match opt(i) {{ None => {{ break unit; }}, Some(x) => {{ x }}, }}; if (c) {{ {F} }} else {{ continue(i + usize(1)); }}; continue(i + usize(1)); }} else {{ break unit; }} }};'),
'pick':(f'{A} let x = loop (i = usize(0)) {{ if (i < k) {{ if (c) {{ break a; }} else {{ unit }}; continue(i + usize(1)); }} else {{ break a; }} }}; release_heap(x);',
 f'{A} let x = loop (i = usize(0)) {{ if (i < k) {{ if (c) {{ break a; }} else {{ unit }}; continue(i + usize(1)); }} else {{ {F} break match opt(n) {{ None => {{ return unit; }}, Some(z) => {{ z }}, }}; }} }}; loan_read(x) {{ |r| see(read(element(array_span(r), usize(0)))) }}; release_heap(x);'),
'inner':(f'{A} let v = loop (i = usize(0)) {{ if (i < k) {{ if (c) {{ {F} return unit; }} else {{ unit }}; continue(i + usize(1)); }} else {{ break i; }} }}; {F}',
 f'{A} let v = loop (i = usize(0)) {{ if (i < k) {{ if (c) {{ return unit; }} else {{ unit }}; continue(i + usize(1)); }} else {{ break i; }} }}; {F}'),
}
for c in sys.argv[1:]:
    for n,(g,b) in G.items():
        r=[]
        for t in (g,b):
            s=P+f'fn f(c: bool, n: usize, m: usize, k: usize) -> unit {{ {t} unit }}\nfn main() -> unit {{ f(true, usize(3), usize(5), usize(2)); f(false, usize(0), usize(0), usize(0)); f(false, usize(4), usize(2), usize(3)) }}\n'
            for d in (s, s.split('fn main')[0]+'fn main() -> unit { unit }\n'):
                q=subprocess.run([c,'--check','/dev/stdin'],input=d,capture_output=True,text=True); r.append('OK' if not q.returncode else q.stderr.split('[')[1].split(']')[0])
        print(c[-14:],n,'good',r[:2],'bad',r[2:], '!!!' if 'OK' in r[2:3] or r[3]=='OK' else '')
