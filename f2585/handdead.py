import sys,subprocess; sys.path[:0]=['/home/user/NewLang_Evidence/f2570','/home/user/NewLang_Evidence/f2585']
from reuse import NODE,DUO,DEND,TRI,build
Z='let zero = usize(1) / usize(0); '
P2=lambda b:DUO.replace('@',b+' '+DEND)
pick='let p = if (n < usize(2)) { p1 } else { p2 }; '
C={}
def add(n,D,b): C[n]=build(D,[b],'同じ関数')
W=NODE+'fn h(i: u8) -> u8 { i }\n'
for u in('unchecked ref_from_ptr(read, p, s)','ref_from_ptr(read, p1, s)'):
    t='約束' if 'unch' in u else '確かめた'
    add(f'{t}：値',W,P2(pick+f'let k = loan_read(d1) {{ |s| let r = {u}; read(r@payload) }}; if (k == u8(2)) {{ {Z}unit }} else {{ unit }};'))
    add(f'{t}：loanの中',W,P2(pick+f'loan_read(d1) {{ |s| let r = {u}; let k = read(r@payload); if (k == u8(2)) {{ {Z}unit }} else {{ unit }} }};'))
    add(f'{t}：書いた後にp1を読む',W,P2(pick+f'loan_read(d1) {{ |s| let r = {u.replace("read, p","write, p")}; store(r@payload, u8(9)); let o = ref_from_ptr(read, p1, s); let k = read(o@payload); if (k == u8(1)) {{ {Z}unit }} else {{ unit }} }};'))
    add(f'{t}：p1を書いた後に読む',W,P2(pick+f'loan_read(d1) {{ |s| let o = ref_from_ptr(write, p1, s); store(o@payload, u8(9)); let r = {u}; let k = read(r@payload); if (k == u8(2)) {{ {Z}unit }} else {{ unit }} }};'))
    add(f'{t}：関数を通す',W,P2(pick+f'let k = loan_read(d1) {{ |s| let r = {u}; h(read(r@payload)) }}; if (k == u8(2)) {{ {Z}unit }} else {{ unit }};'))
M='\nfn main() -> unit { unit }\n'
C['assertの後（既定）']='fn f(n: usize) -> unit { assert(n < usize(5)); if (n == usize(7)) { '+Z+'unit } else { unit } }'+M
C['assert(false)の後']='fn f(n: usize) -> unit { assert(false); '+Z+'unit }'+M
C['仮引数の重なり']='fn f(a: ref<write,u8>, b: ref<write,u8>) -> unit { store(a, u8(1)); store(b, u8(9)); let k = read(a); if (k == u8(9)) { '+Z+'unit } else { unit } }'+M
C['仮引数の重なり、重なる呼出し']=C['仮引数の重なり'].replace('main() -> unit { unit }','main() -> unit { let x = u8(1); loan_write(x) { |p| f(p, p) } }')
C['重なり、2段の呼出し']=C['仮引数の重なり'].replace('fn main() -> unit { unit }','fn g(a: ref<write,u8>) -> unit { f(a, a) }\nfn main() -> unit { unit }')
for k in sys.argv[1:]:
    print('==',k)
    for n,t in C.items():
        open('/tmp/w/hh.nl','w').write(t); q=subprocess.run([k,'--check','/tmp/w/hh.nl'],capture_output=True,text=True); print('  ',n,'受理' if not q.returncode else q.stderr.split('\n')[0].split('error')[-1][:90])
