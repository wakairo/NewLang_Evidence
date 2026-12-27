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
R=[
('a function allocates and chooses, called one time',True,P(MM+CF+'end(o); n',D)),
('called two times',True,P(MM+CF+'end(o); n',D2)),
('called with a known condition',True,P(MM+CF+'end(o); n',D3)),
('called in a loop, a known condition',True,P(MM+CF+'end(o); n',LP.replace('once(c, i)','once(true, i)'))),
('called in a loop, chosen by pick',True,P(MM+'let o = pick(x, y, c); end(o); n',LP).replace('fn once','fn pick(x: Own, y: Own, c: bool) -> Own { if (c) { end(y); x } else { end(x); y } }\nfn once')),
('called in a loop, inline ends',True,P(BOTH+' '+CHOOSE+end('o',5)+' n',LP)),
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
