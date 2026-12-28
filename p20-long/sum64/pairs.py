import subprocess,sys
N=sys.argv[1]
def src(v,w,first,other,n=64):
    s='sum Op { '+', '.join(f'A{i}(u32)' for i in range(1,n+1))+' }\n'
    return s+f'''export(c) fn run(c: u32, x: u32) -> u32 {{
 let a = if (c == u32(0)) {{ Op::A{v}({first}) }} else {{ Op::A{w}({other}) }};
 let o = if (c == u32(1)) {{ Op::A{v}(u32(1)) }} else {{ a }};
 match o {{ '''+' '.join(f'A{i}(p) => {{ '+('p + u32(1)' if i==v else 'u32(0)')+' },' for i in range(1,n+1))+' }\n}\n'
for f,o in(('x','u32(0)'),('u32(5)','x')):
  for v,w in((2,3),(34,3),(2,35),(34,35),(1,33),(33,1),(32,64),(64,32),(1,64),(64,1),(17,49)):
    p=subprocess.run([N,'--check','/dev/stdin'],input=src(v,w,f,o),capture_output=True,text=True); print(f,v,w,p.returncode,p.stderr[11:95].strip())
