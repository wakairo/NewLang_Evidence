# 差分試験: 受理した積の形を全組合せで、参照と比べる
import subprocess,os
F={
'a':('if (y == Z) { return Z; } else { unit }; if (x <= { M / y }) { x * y } else { Z }',lambda x,y,c:x*y if y and x*y<=255 else 0),
'b':('if (y != Z && x > { M / y }) { Z } else { x * y }',lambda x,y,c:x*y if x*y<=255 else 0),
'c':('if (y == Z) { return Z; } else { unit }; if (x <= { c / y }) { let p = x * y; c - p } else { Z }',lambda x,y,c:c-x*y if y and x*y<=c else 0),
'd':('if (y == Z) { return Z; } else { unit }; let q = x / y; x - { q * y }',lambda x,y,c:x%y if y else 0)}
s=''.join(f'export(c) fn f{k}(x: u8, y: u8, c: u8) -> u8 {{ {b.replace("M","u8(255)").replace("Z","u8(0)")} }}\n' for k,(b,_) in F.items())
open('/tmp/q1/p.nl','w').write(s)
q=subprocess.run(['/tmp/b0/newlangc','--emit-c-library','/tmp/q1/p','/tmp/q1/p.nl'],capture_output=True,text=True,env={**os.environ,'OPS':'4'});print(q.returncode,q.stderr[:300],q.stdout[:300])
open('/tmp/q1/pm.c','w').write('#include <stdio.h>\n#include "p.h"\nint main(void){for(int x=0;x<256;x++)for(int y=0;y<256;y++)for(int c=0;c<256;c+=5)printf("%d %d %d %d\\n",fa(x,y,c),fb(x,y,c),fc(x,y,c),fd(x,y,c));}')
subprocess.run('gcc-14 -O1 -fsanitize=undefined -fno-sanitize-recover -I/tmp/q1 /tmp/q1/pm.c /tmp/q1/p.c -o /tmp/q1/pm',shell=True,check=True)
o=subprocess.run('/tmp/q1/pm',capture_output=True,text=True);L=o.stdout.split('\n');i=bad=0
for x in range(256):
  for y in range(256):
    for c in range(0,256,5):
      bad+= L[i]!=' '.join(str(g(x,y,c)) for _,g in F.values()); i+=1
print('rc',o.returncode,'組',i,'食い違い',bad)
# 断るべき形
N=['if (y == Z) { return Z; } else { unit }; if (x <= { M / y } + u8(1)) { x * y } else { Z }',
'if (y == Z) { return Z; } else { unit }; if (y <= { M / y }) { x * y } else { Z }',
'if (y == Z) { return Z; } else { unit }; if (x >= { M / y }) { x * y } else { Z }',
'if (y == Z || c == Z) { return Z; } else { unit }; if (x <= { M / y } || x <= c) { x * y } else { Z }',
'if (y == Z) { return Z; } else { unit }; if (x <= { M % y }) { x * y } else { Z }',
'if (y == Z || y == M) { return Z; } else { unit }; if (x <= { M / y }) { x * { y + u8(1) } } else { Z }',
'if (x <= { M / y }) { x * y } else { Z }',
'if (y == Z) { return Z; } else { unit }; if (x <= { c / y }) { let p = x * y; let r = c - p; if (r >= p) { p + p + p } else { Z } } else { Z }',
'if (y == Z) { return Z; } else { unit }; let q = M / y; if (x <= q) { x * q } else { Z }',
'if (y != Z || x <= u8(1)) { x * y } else { Z }']
for b in N:
    open('/tmp/q1/n.nl','w').write('export(c) fn f(x: u8, y: u8, c: u8) -> u8 { '+b.replace("M","u8(255)").replace("Z","u8(0)")+' }\n')
    q=subprocess.run(['/tmp/b0/newlangc','--check','/tmp/q1/n.nl'],capture_output=True,text=True,env={**os.environ,'OPS':'4'});print(q.returncode,(q.stdout+q.stderr).split('\n')[0][:110])
