"""python3 manyway36.py newlangc…：同じ場所を2つ以上の引数へ渡す呼出しを並べ、--check の（終了コード、秒、MB）を比べる。"""
import subprocess,os,sys
def t(k,f):
    p=subprocess.Popen([k,'--check',f],stdout=-3,stderr=-3); _,s,u=os.wait4(p.pid,0); p.returncode=0; return os.waitstatus_to_exitcode(s),round(u.ru_utime+u.ru_stime,3),u.ru_maxrss//1024
S='struct S { a: u8, b: u8 }\n'
for kind in('同じ重なり','8通り','引数6つ'):
    for m in(50,200,400,800):
        if kind=='引数6つ': P=', '.join(f'p{i}: ref<write,S>' for i in range(6)); f=S+f'fn f({P}) -> u8 {{ '+''.join(f'store(p{i}@a, u8(1)); ' for i in range(6))+'read(p0@a) }\n'; c=['f(w, w, z, z, y, y)','f(w, z, w, z, w, z)','f(w, w, w, w, w, w)']
        else: f=S+'fn f(p: ref<write,S>, q: ref<write,u8>, r: ref<write,u8>) -> u8 { store(p@a, u8(1)); store(q, u8(2)); store(r, u8(3)); read(p@a) }\n'; c=['f(w, w@a, w@a)'] if kind=='同じ重なり' else [f'f({a}, {b}, {d})' for a in 'wz' for b in('w@a','w@b') for d in('w@a','z@b')]
        b=''.join(f'let o{i} = {c[i%len(c)]}; ' for i in range(m)); N='S { a: u8(2), b: u8(2) }'
        open('/tmp/manyway36.nl','w').write(f+f'export(c) fn go(c: bool) -> u8 {{ let x1 = {N}; let x2 = {N}; let x3 = {N}; loan_write(x1) {{ |w| loan_write(x2) {{ |z| loan_write(x3) {{ |y| {b}u8(0) }} }} }} }}\nfn main() -> unit {{ unit }}\n')
        print(kind,m,[t(k,'/tmp/manyway36.nl') for k in sys.argv[1:]])
