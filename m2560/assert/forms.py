import subprocess,re,os
env={**os.environ,'OPS':'4','OPSA':'1'}
def go(src,*a,e=env):
    open('/tmp/q1/a.nl','w').write(src); q=subprocess.run(['/tmp/b0/newlangc',*a,'/tmp/q1/a.nl'],capture_output=True,text=True,env=e)
    m=re.search(r'\[([A-Z0-9-]+)\]',q.stdout+q.stderr); return 'ok' if q.returncode==0 else m[1] if m else (q.stdout+q.stderr)[:120]
P='struct K { v: usize, w: bool }\n'
def f(e): return P+f'fn g(s: span<read,u64>, n: usize, m: usize, x: u64, y: m64, i: i32, k: K) -> usize {{ assert({e}); n }}\nexport(c) fn z(n: usize) -> usize {{ n }}\n'
b={k:v for k,v in os.environ.items()}
for e in ['len(s) == n','n < len(s)','{ len(s) - n } < m','n <= len(s) && len(s) - n >= m','read(element(s, usize(0))) == u64(1)','u64(n) < x','y == y','y + y == y','y & y == y','i < i32(3)','i + i32(1) < i32(3)','x < u64(4) && x + u64(1) < u64(3)','k@v < n','k@w','!k@w','n < len(subspan(s, usize(0), usize(0)))','{ let t = n; t } < m','n / m < usize(9)','m != usize(0) && n / m < usize(9)','m == usize(0) || n / m < usize(9)','{ n + m } < usize(9)','x <= u64(9) / u64(3)']:
    print(e,'| main:',go(f(e),'--check',e=b),'| 試作:',go(f(e),'--check'),'| assume:',go(f(e),'--contracts=assume','--check'))
# use of facts + run
S='''export(c) fn f(n: usize, m: usize) -> usize { assert(m <= usize(100) && n <= usize(100)); assert(m != usize(0) && n / m < usize(9) && n + m < usize(50)); n + m }
'''
for mode in ('check','assume'):
    print(mode, go(S,f'--contracts={mode}','--emit-c-library','/tmp/q1/o'))
    open('/tmp/q1/m.c','w').write('#include <stdio.h>\n#include <stdlib.h>\n#include "o.h"\nint main(int c,char**v){printf("%zu\\n",(size_t)f(strtoul(v[1],0,0),strtoul(v[2],0,0)));}')
    print(subprocess.run('gcc-14 -std=c17 -O2 -fsanitize=undefined,address -I/tmp/q1 /tmp/q1/m.c /tmp/q1/o.c -o /tmp/q1/x; for a in "20 5" "40 5" "3 0" "45 6"; do /tmp/q1/x $a 2>&1|head -2; echo "rc ${PIPESTATUS[0]}"; done',shell=True,capture_output=True,text=True,executable='/bin/bash'))
