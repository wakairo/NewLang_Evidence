import re
src=open('more.py').read().split("R=[\n")[0].replace("C=sys.argv[1]","")
exec(src)
PK=P1+'if (c) { '+end('y',3)+' x } else { '+end('x',3)+' y } }\n'
use=lambda p:' let Own { p: p5, a: a5, d: d5 } = o; let v = loan_read(d5) { |s| let r = ref_from_ptr(read, %s, s); read(r@v) }; let e5 = loan_exclusive_read(d5) { |z| destroy(p5, z) }; let r5 = erase_slot<Cell>(e5); finalize_domain(d5); deallocate(a5, r5); n'%p
T=[('定数trueの関数、古いp1を使う',two('let o = pick(x, y, true);'+use('p1'),PK)),
('定数trueの関数、選ばれなかったp2',two('let o = pick(x, y, true);'+use('p2'),PK)),
('その場、定数true、p1',two('let o = if (true) { '+end('y',3)+' x } else { '+end('x',3)+' y };'+use('p1'))),
('cのまま、p1',two('let o = pick(x, y, c);'+use('p1'),PK)),
('cのまま、p5(正)',two('let o = pick(x, y, c);'+use('p5'),PK)),
('関数がいつもxを返す、p1',two('let o = first(x, y);'+use('p1'),'fn first(x: Own, y: Own) -> Own { '+end('y',3)+' x }\n')),
('if (c)の中で呼ぶ、cを渡す、p1',two('if (c) { let o = pick(x, y, c);'+use('p1')+' } else { '+end('x',8)+end('y',9)+' n }',PK)),
]
for n,t in T:
    open('a.nl','w').write(t+'fn main() -> unit { let x = go(true, u8(3)); let y = go(false, u8(4)); unit }\n')
    q=subprocess.run(['/tmp/b0/newlangc','--check','a.nl'],capture_output=True,text=True)
    m=re.search(r'\[([A-Z0-9-]+)\]: (.*)',q.stdout+q.stderr);print(n,'|','ok' if not q.returncode else m and m[0])
    if n.startswith('cのまま、p5'):
        subprocess.run(['/tmp/b0/newlangc','--emit-c17-to','a.c','a.nl']); 
print(H+MAKE+PK)
