import subprocess
N='/tmp/w/new/b/newlangc'
def t(n,s):
    open('g.nl','w').write(s); r=subprocess.run([N,'--check','g.nl'],capture_output=True,text=True); print(f'{n:34}', 'ok' if r.returncode==0 else r.stderr.strip()[5:190])
for ty in('usize','u32','i32'):
    A=f'assert(a < {ty}(100)); assert(b < {ty}(100)); assert(c < {ty}(100)); '+(f'assert(a >= {ty}(0)); assert(b >= {ty}(0)); assert(c >= {ty}(0)); ' if ty=='i32' else '')
    for n,e in dict(mul_add='a * b + c',paren='(a * b) + c',block='{ a * b } + c',addadd='a + b + c',paren_add='(a + b) + c',let2='X',cmp='a + b < c',cmp2='a < b + c',idx='a + b - b',cast='u64(a) + u64(b)').items():
        body=f'let t = a * b; t + c' if e=='X' else e
        rt='bool' if n.startswith('cmp') else 'u64' if n=='cast' else ty
        t(f'{ty} {n}',f'fn f(a: {ty}, b: {ty}, c: {ty}) -> {rt} {{ {A}{body} }}\nfn main() -> unit {{ unit }}\n')
t('index',"fn f(s: span<read,u8>, a: usize, b: usize) -> u8 { assert(a < usize(4)); assert(b < usize(4)); assert(len(s) > usize(20)); read(element(s, a * usize(4) + b)) }\nfn main() -> unit { unit }\n")
