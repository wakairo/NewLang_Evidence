import itertools,subprocess,collections
V={'n5':'main','q6':'b2d','q7':'3f2'}
bodies={
'等しいで止まる':'if (i == len(s)) { break i; } else { unit }; %s store(element(s, i), u8(1)); continue(i + usize(1), k + usize(1));',
'区間':'if (i >= b) { break k; } else { unit }; %s store(element(s, i), u8(1)); continue(i + usize(1), k + usize(1));',
'並ぶ数':'if (i >= b) { break k; } else { unit }; %s if (i < len(s)) { store(element(s, i), u8(1)); } else { unit }; continue(i + usize(1), k + usize(1));',
'並ぶ数で書く':'if (i >= b) { break k; } else { unit }; %s store(element(s, k), u8(1)); continue(i + usize(1), k + usize(1));',
}
skips=['','if (q == usize(0)) { break k; } else { unit };','if (k >= len(s)) { break k; } else { unit };','if (i > len(s)) { break k; } else { unit };']
# (a,b,k,q)
args=[('usize(0)','len(s)','usize(0)','usize(1)'),('m','n','n','usize(0)'),('n','m','usize(0)','usize(0)'),('usize(0)','n','m','usize(1)'),('t','len(s)','t','usize(1)'),('t','len(s)','usize(0)','usize(1)')]
call=lambda x:'g(s, %s, %s, %s, %s)'%x
def prog(b,sk,calls,loop=True):
    c='\n        '.join(f'let r{i} = {call(x)};' for i,x in enumerate(calls))
    return f'''fn g(s: span<write,u8>, a: usize, b: usize, c: usize, q: usize) -> usize {{
    loop (i = a, k = c) {{ {bodies[b]%skips[sk]} }}
}}
fn f(s: span<write,u8>, n: usize, m: usize) -> usize {{
    loop (t = usize(0)) {{
        if (t >= len(s)) {{ break t; }} else {{ unit }};
        {c}
        continue(t + usize(1));
    }}
}}
'''
def ok(v,t):
    p=subprocess.run([f'/tmp/{v}-b/newlangc','--check','x.nl'],capture_output=True,text=True); return p.returncode==0,p.stderr[:200]
C=collections.Counter(); 
for b in bodies:
  for sk in range(4):
    for n in (1,2):
      for cs in itertools.product(args,repeat=n):
        open('x.nl','w').write(prog(b,sk,cs)); r=[ok(v,0) for v in V]; k=tuple(x[0] for x in r); C[n,k]+=1
        if (k[0] or k[1]) and not k[2]: print('失う',b,sk,[args.index(c) for c in cs],k,r[2][1])
        single=C.setdefault
        if n==1: globals().setdefault('S',{})[b,sk,cs[0]]=k
        elif not k[2] and all(S[b,sk,c][2] for c in cs): print('2回だと断る',b,sk,[args.index(c) for c in cs],k,r[2][1])
        if n==1 and C[n,k]==1: print(k,r[2][1])
print(C)
