import subprocess,os,tempfile,sys
H='export(c) fn f(a: usize, b: usize, c: usize, d: usize, nonnull s: span<read,u8>, p: bool, q: bool, r: bool) -> '
G='assert(a <= usize(9)); assert(b <= usize(9)); assert(c <= usize(9)); assert(d <= usize(9)); assert(c > usize(0)); '
R=[ # 式, 型, 期待する level（書けるようになる段。0=初めから、9=断る）, 同じ意味の版
('(a + b) * c','usize',1,'{ a + b } * c'),('a + (b * c)','usize',1,'a + { b * c }'),('((a))','usize',1,'a'),
('(p && q) || r','bool',1,'{ p && q } || r'),('(a + b) > c','bool',1,'{ a + b } > c'),('a <= (b + c)','bool',1,'a <= { b + c }'),
('a + b > c','bool',2,'{ a + b } > c'),('c < a + b','bool',2,'c < { a + b }'),('a % c == usize(0)','bool',2,'{ a % c } == usize(0)'),
('a + b == c + d','bool',2,'{ a + b } == { c + d }'),('p && a + b > c','bool',2,'p && { a + b } > c'),('len(s) + a < b || q','bool',2,'{ len(s) + a } < b || q'),
('a + b * c','usize',3,'a + { b * c }'),('a * b + c * d','usize',3,'{ a * b } + { c * d }'),('a + b + c','usize',3,'{ a + b } + c'),
('a * b / c','usize',3,'{ a * b } / c'),('a * b % c + d','usize',3,'{ { a * b } % c } + d'),('a + b + c > d * a','bool',3,'{ { a + b } + c } > { d * a }'),
('a < b < c','bool',9,None),('a == b == p','bool',9,None),('p && q || r','bool',9,None),('(a, b)','usize',9,None),('()','usize',9,None),('(a','usize',9,None),
('p == q','bool',9,None),('(p) == q','bool',9,None),('if (a) { b } else { c }','usize',9,None)]
def emit(e,t,l,cc):
    src=H+t+' { '+G+('' if 'len(' not in e else 'let n = len(s); assert(n <= usize(9)); ')+e+' }\n'
    if 'len(' in e: src=src.replace(e+' }\n',e.replace('len(s)','n')+' }\n')
    with tempfile.TemporaryDirectory() as d:
        open(d+'/x.nl','w').write(src); q=subprocess.run([cc,'--emit-c-library',d+'/o',d+'/x.nl'],capture_output=True,text=True,env={**os.environ,'OPS':str(l)})
        return (q.returncode==0, open(d+'/o.c').read() if q.returncode==0 else (q.stdout+q.stderr).strip().split(': ',1)[-1][:110])
if __name__=='__main__':
    bad=0
    for e,t,need,same in R:
        res=[emit(e,t,l,sys.argv[1]) for l in range(4)]
        ok=[r[0] for r in res]==[l>=need for l in range(4)]
        eq='-' if need==9 else all(res[l][1]==emit(same,t,l,sys.argv[1])[1] for l in range(need,4))
        import re
        bad+=not ok or eq is False
        print('OK ' if ok and eq is not False else 'NG ',e,[r[0] for r in res],'same C:',eq,'' if need!=9 and ok else res[3][1][:110].replace('\n',' '))
    print('bad',bad)
