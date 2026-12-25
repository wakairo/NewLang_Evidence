import subprocess
H=lambda n:'loop (i = usize(0), m = %s) { if (i < usize(2)) { continue(i + usize(1), m); } else { break m; } }'%n
def t(name,body):
    s='fn f(s: span<read,usize>, t: span<read,usize>, n: usize, c: bool) -> usize { let size = len(s); '+body+' }\nfn main() -> unit { unit }\n'; o=[]
    for k in('m12','c11'):
        q=subprocess.run([f'/home/user/w/{k}/newlangc','--check','/dev/stdin'],input=s,capture_output=True,text=True); o.append(q.stderr[q.stderr.find('[')+1:q.stderr.find(']')] if q.returncode else 'OK')
    print(name,o)
G='if (n > size) { return usize(0); } else { unit }; '
for w,a in(('plain','n'),('loop',H('n'))):
    t(w+' BAD one arm keeps k<=size, other k=len(t); used after',G+f'let k = if (c) {{ {a} }} else {{ len(t) }}; size - k')
    t(w+' ok same, used under c',G+f'let k = if (c) {{ {a} }} else {{ len(t) }}; if (c) {{ size - k }} else {{ usize(0) }}')
    t(w+' BAD same, used under not c',G+f'let k = if (c) {{ {a} }} else {{ len(t) }}; if (c) {{ usize(0) }} else {{ size - k }}')
    t(w+' ok both arms, different bounds, later both conditions',f'let k = if (c) {{ {a} }} else {{ len(t) }}; if (n <= size) {{ if (len(t) <= size) {{ size - k }} else {{ usize(0) }} }} else {{ usize(0) }}')
    t(w+' BAD both arms, later one condition',f'let k = if (c) {{ {a} }} else {{ len(t) }}; if (n <= size) {{ size - k }} else {{ usize(0) }}')
    t(w+' BAD arm asks n<=size, use n after',f'let k = if (c) {{ if (n <= size) {{ {a} }} else {{ return usize(0); }} }} else {{ usize(0) }}; size - n')
    t(w+' ok arm asks n<=size, use n after under c',f'let k = if (c) {{ if (n <= size) {{ {a} }} else {{ return usize(0); }} }} else {{ usize(0) }}; if (c) {{ size - n }} else {{ k }}')
