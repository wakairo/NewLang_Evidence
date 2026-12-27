import re,subprocess,sys
src=open('other_owner.py').read().split("ROWS = [")[0]; exec(src)
F=H+MAKE+END
G='fn go(c: bool, n: u8) -> u8 { match try_allocate_one<Cell>() { None => { n }, Some(g1) => { match try_allocate_one<Cell>() { None => { let OneBacking { allocation, raw } = g1; deallocate(allocation, raw); n }, Some(g2) => { '
two=lambda b,head='': H+head+G+BOTH+' '+b+' }, } }, } }\n'
P1='fn pick(x: Own, y: Own, c: bool) -> Own { '
inl=lambda o,k: end(o,k)
S='let o = if (c) { '
MM='let x = make(g1, u8(1)); let y = make(g2, u8(2)); '
F2=lambda b: F+G+b+' }, } }, } }\n'
CF='let o = if (c) { end(y); x } else { end(x); y }; '
MM='let x = make(g1, u8(1)); let y = make(g2, u8(2)); '
CF='let o = if (c) { end(y); x } else { end(x); y }; '
LP='fn go(c: bool, n: u8) -> u8 { loop (i = u8(0)) { if (i < u8(3)) { let q = once(c, i); continue(i + u8(1)); } else { break n; } } }\n'
O=lambda b: F+G.replace('fn go','fn once')+b+' }, } }, } }\n'+LP
D='fn go(c: bool, n: u8) -> u8 { once(c, n) }\n'
D2='fn go(c: bool, n: u8) -> u8 { let a = once(c, n); once(c, a) }\n'
D3='fn go(c: bool, n: u8) -> u8 { once(true, n) }\n'
P=lambda b,d: F+G.replace('fn go','fn once')+b+' }, } }, } }\n'+d
LQ='fn go(c: bool, n: u8) -> u8 { loop (i = u8(0)) { if (i < u8(3)) { '+(G+MM+CF+'end(o); n }, } }, } }').split('{',1)[1].rsplit('}',1)[0].join(['let q = {','};'])+' continue(i + u8(1)); } else { break n; } } }\n'
RD=lambda o,v: f'let q{v} = read({o}@p); let {v} = loan_read({o}@d) {{ |s| let r = ref_from_ptr(read, q{v}, s); read(r@v) }}; '
WR=lambda o,v: f'let q{v} = read({o}@p); let {v} = loan_read({o}@d) {{ |s| let r = ref_from_ptr(write, q{v}, s); replace(r@v, u8(9)) }}; '
HD=lambda o,v,rw,op: f'let {v} = loan_read({o}@d) {{ |s| let r = ref_from_ptr({rw}, {o}@p, s); {op} }}; '
RAW='let o = if (c) { let OneBacking { allocation: a3, raw: r3 } = g2; deallocate(a3, r3); g1 } else { let OneBacking { allocation: a3, raw: r3 } = g1; deallocate(a3, r3); g2 }; let OneBacking { allocation: a4, raw: r4 } = o; deallocate(a4, r4); n'
P2=lambda b,d: H+G.replace('fn go','fn once')+b+' }, } }, } }\n'+d
PR='fn praw(g1: OneBacking, g2: OneBacking, c: bool) -> OneBacking { if (c) { let OneBacking { allocation: a3, raw: r3 } = g2; deallocate(a3, r3); return g1; } else { }; let OneBacking { allocation: a3, raw: r3 } = g1; deallocate(a3, r3); g2 }\n'
RD=lambda o,p,v: f'let {v} = loan_read({o}@d) {{ |s| let r = ref_from_ptr(read, {p}, s); read(r@v) }}; '
WR=lambda o,p,v: f'let {v} = loan_read({o}@d) {{ |s| let r = ref_from_ptr(write, {p}, s); replace(r@v, u8(9)) }}; '
EX=' let Own { p: p5, a: a5, d: d5 } = o; let ov = loan_read(d5) { |s| let r = ref_from_ptr(write, p5, s); replace(r@v, u8(9)) }; let e5 = loan_exclusive_read(d5) { |z| destroy(p5, z) }; let r5 = erase_slot<Cell>(e5); finalize_domain(d5); deallocate(a5, r5); n'
B=BOTH+' '
A=lambda t,e,c='c': f'let o = if ({c}) {{ {t}'+end('y',3)+f' x }} else {{ {e}'+end('x',4)+' y }; '
Z=end('o',5)+' n'
def ap(o,k,rw):
    op='replace(r@v, u8(9))' if rw=='write' else 'read(r@v)'
    return f'let Own {{ p: p{k}, a: a{k}, d: d{k} }} = {o}; let v{k} = loan_read(d{k}) {{ |s| let r = ref_from_ptr({rw}, p{k}, s); {op} }}; '
fin=lambda k: f'let e{k} = loan_exclusive_read(d{k}) {{ |z| destroy(p{k}, z) }}; let r{k} = erase_slot<Cell>(e{k}); finalize_domain(d{k}); deallocate(a{k}, r{k});'
re2=lambda o,k,rw: ap(o,k,rw)+f'let {o}{o} = Own {{ p: p{k}, a: a{k}, d: d{k} }}; '
Q=lambda t,e,c='c',x='x',y='y': f'let o = if ({c}) {{ {t} {x} }} else {{ {e} {y} }}; '
Z=end('o',5)+' n'
XY=dict(x='xx',y='yy')
R=[
('read before the choice',True,two(re2('x',7,'read')+re2('y',8,'read')+Q(end('yy',3),end('xx',4),**XY)+Z)),
('the smaller one is chosen by content',True,two(re2('x',7,'read')+re2('y',8,'read')+Q(end('yy',3),end('xx',4),'v7 < v8',**XY)+Z)),
('written before the choice',True,two(re2('x',7,'write')+re2('y',8,'write')+Q(end('yy',3),end('xx',4),**XY)+Z)),
('both arms read the other one, then end it',True,two(Q(ap('y',7,'read')+fin(7),ap('x',8,'read')+fin(8))+Z)),
('both arms write the other one, then end it',True,two(Q(ap('y',7,'write')+fin(7),ap('x',8,'write')+fin(8))+Z)),
('written after the choice',True,two(Q(end('y',3),end('x',4))+EX)),
('a pointer field copied out after the choice',True,two(Q(end('y',3),end('x',4))+'let q = read(o@p); '+Z)),
('raw grants, called one time',True,P2(RAW,D)),
('raw grants, called in a loop',True,P2(RAW,LP)),
('raw grants, return in one arm, in a function',True,P2('let o = praw(g1, g2, c); let OneBacking { allocation: a4, raw: r4 } = o; deallocate(a4, r4); n',D).replace('fn once',PR+'fn once')),
('raw grants, both arms return',True,P2('let o = praw(g1, g2, c); let OneBacking { allocation: a4, raw: r4 } = o; deallocate(a4, r4); n',D).replace('fn once','fn praw(g1: OneBacking, g2: OneBacking, c: bool) -> OneBacking { if (c) { let OneBacking { allocation: a3, raw: r3 } = g2; deallocate(a3, r3); return g1; } else { let OneBacking { allocation: a3, raw: r3 } = g1; deallocate(a3, r3); return g2; } }\nfn once')),
('live roots, both arms return, in a function',True,F2(MM+'let o = pick(x, y, c); end(o); n').replace('fn go','fn pick(x: Own, y: Own, c: bool) -> Own { if (c) { end(y); return x; } else { end(x); return y; } }\nfn go')),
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
