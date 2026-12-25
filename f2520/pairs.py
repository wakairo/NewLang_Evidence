# HeapPrefix（§3.2d）の固定した対。未実装なので、実装された版に流す。python3 pairs.py newlangc   bad の受理は !!!
import subprocess,sys
O='fn main() -> unit { unit }\n'; ST='struct S { d: HeapPrefix<u8>, n: usize }\n'
F=lambda body,args='',top='':top+'fn f(p: HeapPrefix<u8>'+args+') -> HeapPrefix<u8> { '+body+' p }\n'+O
W=lambda b:'let ok = loan_write(p) { |w| '+b+' };'
C={
# the body of fill_next runs 0 to n times
'once-fact':(1,F('let x = usize(0); if (usize(0) < len(s)) { let ok = loan_write(x) { |c| loan_write(p) { |w| fill_next(w, n, { |i| let v = read(element(s, read(c))); %s; v }) } }; unit } else { unit };',', s: span<read,u8>, n: usize'),('store(c, usize(99))','store(c, usize(0))')),
'zero-times':(1,F('let x = usize(9); let ok = loan_write(x) { |c| loan_write(p) { |w| fill_next(w, n, { |i| store(c, usize(0)); u8(1) }) } }; if (usize(0) < len(s)) { let v = read(element(s, %s)); unit } else { unit };',', s: span<read,u8>, n: usize'),('x','usize(0)')),
'consume':(1,F(W('fill_next(w, n, { |i| %s u8(1) })')+' %s',', n: usize, q: HeapArray<u8>'),(('release_heap(q);',''),('','release_heap(q);'))),
'own-inside':(0,F(W('fill_next(w, n, { |i| match try_heap_array<u8>(usize(1)) { None => { u8(0) }, Some(q) => { release_heap(q); u8(1) }, } })'),', n: usize'),None),
'leak-inside':(1,F(W('fill_next(w, n, { |i| match try_heap_array<u8>(usize(1)) { None => { u8(0) }, Some(q) => { %s u8(1) }, } })'),', n: usize'),('','release_heap(q);')),
'index':(1,F('if (n <= len(s)) { '+W('fill_next(w, n, { |i| read(element(s, %s)) })')+' unit } else { unit };',', s: span<read,u8>, n: usize'),('i + usize(1)','i')),
# the same owner changes while the body runs
'alias-block':(1,F('let ok = loan_write(p) { |w| loan_write(p) { |v| fill_next(w, n, { |i| %s u8(1) }) } };',', n: usize'),('let k = push(v, u8(2));','')),
'alias-callee':(1,ST+'fn g(b: ref<write,S>) -> bool { push(b@d, u8(2)) }\nfn f(a: ref<write,S>, b: ref<write,S>, n: usize) -> bool { fill_next(a@d, n, { |i| %s u8(1) }) }\n'+O,('let k = g(b);','')),
# facts about the written count. push-false/ok is safe, but the specification does not require it (#2520)
'count-after-push':(1,F('let ok = loan_write(p) { |w| loan_read(p) { |r| let m = len(array_span(r)); let k = push(w, u8(1)); if (m == n) { if (n <= len(s)) { if (usize(0) < %s) { let v = read(element(s, n - usize(1))); k } else { k } } else { k } } else { k } } };',', s: span<read,u8>, n: usize'),('len(array_span(r))','n')),
'count-is-capacity':(1,F('let v = loan_read(p) { |r| let z = array_span(r); if (usize(0) < %s) { read(element(z, usize(0))) } else { u8(0) } };'),('capacity(r)','len(z)')),
'push-false':(1,F(W('let k = push(w, u8(1)); if (%s) { let v = read(element(array_span(w), usize(0))); k } else { k }')),('true','k')),
# owners
'fill-rest-twice':(1,'fn f(p: HeapPrefix<u8>) -> unit { let a = fill_rest(p); release_heap(a); %s }\n'+O,('release_heap(p)','unit')),
'rest-while-lent':(1,F('let ok = loan_write(p) { |w| %s true };'),('let a = fill_rest(p); release_heap(a);','')),
'replace':(1,'fn f(p: HeapPrefix<u8>, q: HeapPrefix<u8>) -> HeapPrefix<u8> { %s release_heap(q); p }\n'+O,('loan_write(p) { |a| loan_write(q) { |b| swap(a, b) } };','')),
'self-append':(0,F(W('append(w, array_span(w))')),None),
'user-push':(0,'fn push(a: u8) -> u8 { a }\nfn append(a: u8) -> u8 { a }\nfn capacity(a: u8) -> u8 { a }\nfn main() -> unit { let x = push(append(capacity(u8(1)))); unit }\n',None),
}
def texts():
    for n,(_,s,v) in C.items():
        if v is None: yield n+'/ok',s
        elif isinstance(v[0],tuple): yield n+'/bad',s%v[0]; yield n+'/ok',s%v[1]
        else: yield n+'/bad',s%v[0]; yield n+'/ok',s%v[1]
if __name__=='__main__':
    for n,s in texts():
        q=subprocess.run([sys.argv[1],'--check','/dev/stdin'],input=s,capture_output=True,text=True,timeout=60); t=q.stderr
        r='OK' if q.returncode==0 else t[t.find('['):t.find(']')+1]; print('!!!' if n.endswith('bad') and r=='OK' else ' ? ' if n.endswith('ok') and r!='OK' else '   ',n,r)
