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
R=[
('loop calls a function that chooses',True,O(MM+CF+'end(o); n')),
('the same without a choice',True,O(MM+'end(y); end(x); n')),
('the same with ends in both arms',True,O(MM+'if (c) { end(y); end(x) } else { end(x); end(y) }; n')),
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
