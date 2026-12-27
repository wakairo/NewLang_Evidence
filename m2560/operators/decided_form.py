import re,subprocess,os,tempfile
H='export(c) fn f(a: usize, b: usize, c: usize, d: usize, nonnull s: span<read,u8>, p: bool, q: bool, r: bool) -> '
G='assert(a <= usize(9)); assert(b <= usize(9)); assert(c <= usize(9)); assert(d <= usize(9)); assert(c > usize(0)); let n = len(s); assert(n <= usize(9)); '
def one(body,t,ce=None,extra=''):
    src=H+t+' { '+G+body+' }\n'+extra
    with tempfile.TemporaryDirectory() as D:
        open(D+'/x.nl','w').write(src); q=subprocess.run(['/tmp/b0/newlangc','--emit-c-library',D+'/o',D+'/x.nl'],capture_output=True,text=True,env={**os.environ,'OPS':'4','OPSA':'1'})
        if q.returncode: return 'refused '+(q.stdout+q.stderr).strip().split(': ',1)[-1][:120].replace('\n',' ')
        if ce is None: return 'ACCEPTED'
        open(D+'/m.c','w').write('#include "o.h"\n#include <stdio.h>\n#include <stdbool.h>\nint main(void){static const unsigned char s[9];for(size_t a=0;a<10;a++)for(size_t b=0;b<10;b++)for(size_t c=1;c<10;c++)for(size_t d=0;d<10;d+=3)for(int z=0;z<8;z++)for(size_t n=0;n<10;n+=3){bool p=z&1,q=z&2,r=z&4;(void)r;(void)q;(void)p;if(f(a,b,c,d,s,n,p,q,r)!=('+ce+')){puts("WRONG");return 1;}}puts("same as C");}')
        g=subprocess.run(['gcc-14','-std=gnu17','-I'+D,D+'/m.c',D+'/o.c','-o',D+'/m'],capture_output=True,text=True)
        return g.stderr[:300] or subprocess.run([D+'/m'],capture_output=True,text=True).stdout.strip()
def c(e): return re.sub(r'usize\((\d+)\)',r'(size_t)\1',e).replace('{','(').replace('}',')')
for e,t in [('a + b * c','usize'),('a * b % c + d','usize'),('a + b + c > d * a','bool'),('p || q && r','bool'),('p && q || r','bool'),('p && q || r && p || q','bool'),('p || q && r || p && q','bool'),('a < b && b < c || p','bool'),('a + b > c || p && a % c == usize(0)','bool'),
 ('{ a + b } * c','usize'),('a * { b + c }','usize'),('a * { b + c } + d','usize'),('{ a + b } * { c + d }','usize'),('{ { a + b } * c } + d','usize'),('p && { q || r }','bool'),('{ p || q } && r','bool'),('{ a + b } > c && p','bool'),('{ a + b } * c > d || q','bool')]: print(e,'|',one(e,t,c(e)))
print('--- if の条件、文の先頭、match、assert、引数、欄')
for b,t in [('if ({ a + b } * c > d) { u8(1) } else { u8(0) }','u8'),('if (d < { a + b } * c) { u8(1) } else { u8(0) }','u8'),('let x = { a + b } * c; x','usize'),('{ a + b } * c','usize'),('unit; { a + b } * c','usize'),('assert({ a + b } * c >= a); a','usize'),('return { a + b } * c;','usize'),('id({ a + b } * c)','usize'),
 ('match { a + b } * c > d { true => { u8(1) }, false => { u8(0) }, }','u8'),('let z = P { x: { a + b } * c }; z@x','usize')]: print(b,'|',one(b,t,None,'fn id(v: usize) -> usize { v }\nstruct P { x: usize }\n'))
print('--- 断るべき')
for e,t in [('(a + b) * c','usize'),('p && (q || r)','bool'),('a < b < c','bool'),('a == b != p','bool'),('{ a < b } < c','bool'),('u32(1) << a + b','u32'),('u32(1) << a << b','u32'),('u32(8) + u32(1) << a','u32'),('u32(3) * u32(1) << a','u32'),('u32(1) << a * b','u32'),('a & b == c','bool'),('a ^ b','usize'),('a | b','usize')]: print(e,'|',one(e,t))
print('--- shift と比較', one('u32(1) << a < u32(8)','bool'), '|', one('u32(1) << a < u32(8)','bool','(1u << a) < 8u'))
