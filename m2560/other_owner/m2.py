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
R=[
('made and ended by functions',True,F2(MM+CF+'end(o); n')),
('made by a function, ended inline',True,F2(MM+CHOOSE+end('o',5)+' n')),
('made inline, ended by a function',True,F2(BOTH+' '+CF+'end(o); n')),
('made and ended by functions, chosen in a function',True,F2(MM+'let o = pick(x, y, c); end(o); n').replace('fn go','fn pick(x: Own, y: Own, c: bool) -> Own { if (c) { end(y); x } else { end(x); y } }\nfn go')),
('no struct: Allocation and Storage pairs OneBacking',True,H+G+'let o = if (c) { let OneBacking { allocation: a3, raw: r3 } = g2; deallocate(a3, r3); g1 } else { let OneBacking { allocation: a3, raw: r3 } = g1; deallocate(a3, r3); g2 }; let OneBacking { allocation: a4, raw: r4 } = o; deallocate(a4, r4); n }, } }, } }\n'),
('same owner in both arms, made by a function',True,F2(MM+'end(y); let o = if (c) { x } else { x }; end(o); n')),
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
