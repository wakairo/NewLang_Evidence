import subprocess,itertools
def run(s):
    open('/tmp/q.nl','w').write(s); q=subprocess.run(['/tmp/b0/newlangc','--emit-c-library','/tmp/q','/tmp/q.nl'],capture_output=True,text=True)
    import re; m=re.search(r'\[([A-Z0-9-]+)\]',q.stdout+q.stderr); return 'ok' if q.returncode==0 else (m[1] if m else (q.stdout+q.stderr)[:60])
M={'usize':'usize(18446744073709551615)','u8':'u8(255)','u16':'u16(65535)','u32':'u32(4294967295)','u64':'u64(18446744073709551615)','i32':'i32(2147483647)','i64':'i64(9223372036854775807)'}
S=[('和: b<=MAX-a','','if (b <= { M - a }) { a + b } else { Z }'),
('積: x<=MAX/y','if (y <= Z) { return Z; } else { unit };','if (x <= { M / y }) { x * y } else { Z }'),
('積: 商に名前','if (y <= Z) { return Z; } else { unit }; let q = M / y;','if (x > q) { return Z; } else { unit }; x * y'),
('積: 逆の順','if (y <= Z) { return Z; } else { unit };','if (x <= { M / y }) { y * x } else { Z }'),
('積: assert','assert(y > Z); let q = M / y; assert(x <= q);','x * y'),
('積: 小さい上限 1000','if (y <= Z) { return Z; } else { unit };','if (x <= { N / y }) { x * y } else { Z }'),
('積: 上限が変数','if (y <= Z) { return Z; } else { unit };','if (x <= { c / y }) { x * y } else { Z }'),
('積: y=0 を先に分ける','','if (y != Z && x > { M / y }) { Z } else { x * y }'),
('商*除数: x/y*y','if (y <= Z) { return Z; } else { unit };','{ x / y } * y'),
('確かめ無し(断るべき)','if (y <= Z) { return Z; } else { unit };','x * y'),
('別の値で確かめ(断るべき)','if (y <= Z || c <= Z) { return Z; } else { unit };','if (x <= { M / c }) { x * y } else { Z }')]
T=['u8','u16','u32','u64','usize','i32','i64']
print('形 |',' | '.join(T))
for n,g,e in S:
    r=[]
    for t in T:
        z=f'{t}(0)'; k='100' if t=='u8' else '1000'
        body=(g+' '+e).replace('M ',M[t]+' ').replace('Z',z).replace('N ',f'{t}({k}) ')
        v=('a','b') if n[0]=='和' else ('x','y')
        neg=f'if ({v[0]} < {z} || {v[1]} < {z} || c < {z}) {{ return {z}; }} else {{ unit }}; '
        r.append(run(f'export(c) fn f({v[0]}: {t}, {v[1]}: {t}, c: {t}) -> {t} {{ {neg}{body} }}\n'))
    print(n,'|',' | '.join(r))
