import re,subprocess,sys
src=open('other_owner.py').read().split("ROWS = [")[0]; exec(src)
F=H+MAKE+END
G='fn go(c: bool, n: u8) -> u8 { match try_allocate_one<Cell>() { None => { n }, Some(g1) => { match try_allocate_one<Cell>() { None => { let OneBacking { allocation, raw } = g1; deallocate(allocation, raw); n }, Some(g2) => { '
two=lambda b,head='': H+head+G+BOTH+' '+b+' }, } }, } }\n'
P1='fn pick(x: Own, y: Own, c: bool) -> Own { '
inl=lambda o,k: end(o,k)
S='let o = if (c) { '
R=[
('if, tail',True,two(CHOOSE+end('o',5)+' n')),
('if in a function',True,two('let o = pick(x, y, c); '+end('o',5)+' n',P1+'if (c) { '+end('y',3)+' x } else { '+end('x',3)+' y } }\n')),
('if in a function, x returned early',True,two('let o = pick(x, y, c); '+end('o',5)+' n',P1+'if (c) { '+end('y',3)+' return x; } else { unit }; '+end('x',4)+' y }\n')),
('both arms return',True,two('let o = pick(x, y, c); '+end('o',5)+' n',P1+'if (c) { '+end('y',3)+' return x; } else { '+end('x',4)+' return y; } }\n')),
('match on a Copy sum',True,two('let k = if (c) { Which::First } else { Which::Second }; let o = match k { First => { '+end('y',3)+' x }, Second => { '+end('x',3)+' y }, }; '+end('o',5)+' n','sum Which { First, Second, }\n')),
('match on Option<u8>',True,two('let k = if (c) { Option<u8>::Some(n) } else { Option<u8>::None }; let o = match k { None => { '+end('y',3)+' x }, Some(q) => { '+end('x',3)+' y }, }; '+end('o',5)+' n')),
('renamed inside an arm',True,two(S+end('y',3)+' let q = x; q } else { '+end('x',3)+' y }; '+end('o',5)+' n')),
('taken apart and rebuilt in an arm',True,two(S+end('y',3)+' let Own { p: p7, a: a7, d: d7 } = x; Own { p: p7, a: a7, d: d7 } } else { '+end('x',3)+' y }; '+end('o',5)+' n')),
('an arm writes the chosen one',True,two(S+end('y',3)+' let Own { p: p7, a: a7, d: d7 } = x; let old = loan_read(d7) { |s| let r = ref_from_ptr(write, p7, s); replace(r@v, u8(9)) }; Own { p: p7, a: a7, d: d7 } } else { '+end('x',3)+' y }; '+end('o',5)+' n')),
('nobody ended: both kept in the other order',True,two('let w = if (c) { Two { l: x, r: y } } else { Two { l: y, r: x } }; let Two { l, r } = w; '+end('l',5)+end('r',6)+' n','struct Two { l: Own, r: Own }\n')),
('nested if in one arm',True,two('let o = if (c) { '+end('y',3)+' if (n < u8(9)) { x } else { x } } else { '+end('x',3)+' y }; '+end('o',5)+' n')),
('chosen two times',True,two(CHOOSE+' let o2 = if (n < u8(9)) { o } else { o }; '+end('o2',5)+' n')),
('chosen, then ended by a function',True,two(CHOOSE+' end(o); n',END)),
('chosen, ended by the other pointer, by a function',False,two(CHOOSE+' let Own { p: p5, a: a5, d: d5 } = o; end(Own { p: p1, a: a5, d: d5 }); n',END)),
('old x used after choice',False,two(CHOOSE+end('o',5)+end('x',6)+' n')),
('chosen inside a loop, in a function',True,F+'fn once(c: bool, n: u8) -> u8 { match try_allocate_one<Cell>() { None => { n }, Some(g1) => { match try_allocate_one<Cell>() { None => { let OneBacking { allocation, raw } = g1; deallocate(allocation, raw); n }, Some(g2) => { let x = make(g1, u8(1)); let y = make(g2, u8(2)); let o = if (c) { end(y); x } else { end(x); y }; end(o); n }, } }, } }\nfn go(c: bool, n: u8) -> u8 { loop (i = u8(0)) { if (i < u8(3)) { let q = once(c, i); continue(i + u8(1)); } else { break n; } } }\n'),
('three owners, nested if',True,F+'fn three(x: Own, y: Own, z: Own, c: bool, k: bool) -> Own { if (c) { end(y); if (k) { end(z); x } else { end(x); z } } else { end(x); end(z); y } }\nfn go(c: bool, n: u8) -> u8 { n }\n'),
('three owners, two ifs',True,F+'fn three(x: Own, y: Own, z: Own, c: bool, k: bool) -> Own { let o = if (c) { end(y); x } else { end(x); y }; if (k) { end(z); o } else { end(o); z } }\nfn go(c: bool, n: u8) -> u8 { n }\n'),
('the pointer of x used under the same condition',True,two(CHOOSE+' let Own { p: p5, a: a5, d: d5 } = o; let v = if (c) { loan_read(d5) { |s| let r = ref_from_ptr(read, p1, s); read(r@v) } } else { u8(0) }; let e5 = loan_exclusive_read(d5) { |z| destroy(p5, z) }; let r5 = erase_slot<Cell>(e5); finalize_domain(d5); deallocate(a5, r5); n')),
('the pointer of x used under the other condition',False,two(CHOOSE+' let Own { p: p5, a: a5, d: d5 } = o; let v = if (c) { u8(0) } else { loan_read(d5) { |s| let r = ref_from_ptr(read, p1, s); read(r@v) } }; let e5 = loan_exclusive_read(d5) { |z| destroy(p5, z) }; let r5 = erase_slot<Cell>(e5); finalize_domain(d5); deallocate(a5, r5); n')),
('a ref to x alive over the choice',False,two('let v = loan_read(x) { |s| let o = if (c) { '+end('y',3)+' x } else { '+end('x',3)+' y }; '+end('o',5)+' u8(1) }; n')),
('the arm ends the chosen node and gives a rebuilt struct',False,two(S+end('y',3)+' let Own { p: p7, a: a7, d: d7 } = x; let e7 = loan_exclusive_read(d7) { |z| destroy(p7, z) }; let r7 = erase_slot<Cell>(e7); deallocate(a7, r7); Own { p: p7, a: a7, d: d7 } } else { '+end('x',3)+' y }; '+end('o',5)+' n')),
('parts: allocation and domain of x, pointer of y',False,two('let Own { p: p7, a: a7, d: d7 } = x; let Own { p: p8, a: a8, d: d8 } = y; let o = if (c) { Own { p: p8, a: a7, d: d7 } } else { Own { p: p7, a: a8, d: d8 } }; '+end('o',5)+' n')),
('the choice is discarded',False,two(CHOOSE+' n')),
('a function, called with the two owners exchanged',True,two('let o = pick(y, x, c); '+end('o',5)+' n',P1+'if (c) { '+end('y',3)+' x } else { '+end('x',3)+' y } }\n')),
('a function, called with the same owner two times',False,two('let o = pick(x, x, c); '+end('o',5)+end('y',6)+' n',P1+'if (c) { '+end('y',3)+' x } else { '+end('x',3)+' y } }\n')),
('a function, an arm forgets the other',False,two('let o = pick(x, y, c); '+end('o',5)+' n',P1+'if (c) { x } else { '+end('x',3)+' y } }\n')),
('break with one of them',True,two('let o = loop (i = u8(0)) { if (c) { '+end('y',3)+' break x; } else { '+end('x',3)+' break y; } }; '+end('o',5)+' n')),
('fresh in one arm',True,H+G.replace('Some(g2) => { ','Some(g2) => { ')+make('g1','u8(1)','x',1)+'let o = if (c) { let OneBacking { allocation: a8, raw: r8 } = g2; deallocate(a8, r8); x } else { '+end('x',3)+make('g2','u8(5)','y',2)+' y }; '+end('o',5)+' n }, } }, } }\n'),
('a value fact of x believed after the choice',False,two(CHOOSE+READ+' let w = u8(100) / { u8(200) - v }; n')),
('heap arrays: one chosen, the other released',True,'fn go(c: bool, n: u8) -> u8 { match try_heap_array<u8>(usize(3)) { None => { n }, Some(x) => { match try_heap_array<u8>(usize(5)) { None => { release_heap(x); n }, Some(y) => { let o = if (c) { release_heap(y); x } else { release_heap(x); y }; release_heap(o); n }, } }, } }\n'),
]
C=sys.argv[1]
print('name\tshould\tresult')
for name,good,t in R:
    M='fn main() -> unit { let x = go(true, u8(3)); let y = go(false, u8(4)); unit }\n'
    open('a.nl','w').write(t+M)
    q=subprocess.run([C,'--check','a.nl'],capture_output=True,text=True)
    m=re.search(r'error\((\w+)\)\[([A-Z0-9-]+)\]: (.*)',q.stdout+q.stderr)
    r='accepted' if not q.returncode else f'{m[1]} {m[2]} | {m[3]}' if m else 'CRASH'
    if not q.returncode:
        q=subprocess.run([C,'--emit-c17-to','a.c','a.nl'],capture_output=True,text=True)
        if q.returncode: r+=' , NO C: '+(q.stderr+q.stdout)[:200]
        else:
            g=subprocess.run('gcc-14 -std=c17 -fsanitize=address,undefined -fno-sanitize-recover=all a.c -o a && ./a',shell=True,capture_output=True,text=True)
            r+=', runs' if not g.returncode and not g.stderr else ', BAD RUN '+g.stderr[:200]
    print(f'{name}\t{"right" if good else "wrong"}\t{r}',flush=True)
