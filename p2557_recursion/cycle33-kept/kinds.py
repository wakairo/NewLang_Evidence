import subprocess,sys,itertools
from concurrent.futures import ThreadPoolExecutor
V=sys.argv[1:]
CH=lambda names,init,last,ty:(''.join(f'let {a} = {init}; ' for a in names[:-1])+f'let {names[-1]} = {last}; ', ''.join(f'let t{i} = {names[min(i+1,len(names)-1)]}; loan_write({a}) {{ |w| store(w, t{i}) }}; ' for i,a in enumerate(names)))
def prog(kind,merge,k,bad):
    nm=[f'x{i}' for i in range(k+1)]; decl='';pre='';post='unit;'
    if kind=='bool': ini,last,use='g','true' if bad else 'g','if (x0) { let d = q - p; } else { unit };'; pre='let g = p <= q; '
    if kind=='num': ini,last,use='p','q' if bad else 'p','if (p <= r) { let d = r - x0; } else { unit };'
    if kind=='sum': decl='sum E { No, Yes(u8), }\n'; ini,last,use='e',('E::Yes(q)' if bad else 'e'),'if (p <= r) { let d = match x0 { No => { u8(0) }, Yes(z) => { r - z }, }; } else { unit };'; pre='let e = E::Yes(p); '
    if kind=='tag': decl='sum E { No, Yes(u8), }\n'; ini,last,use='E::No',('E::Yes(q)' if bad else 'E::No'),'let d = match x0 { No => { u8(0) }, Yes(z) => { u8(0) - z }, };'
    if kind=='arr': ini,last,use='a',('Array<u8, 2>{q, q}' if bad else 'a'),'if (p <= r) { let v = loan_read(x0) { |s| read(element(array_span(s), usize(0))) }; let d = r - v; } else { unit };'; pre='let a = Array<u8, 2>{p, p}; '
    if kind=='pair': decl='struct R { a: u8, b: u8 }\n'; ini,last,use='R { a: p, b: p }',('R { a: p, b: q }' if bad else 'R { a: p, b: p }'),'if (p <= r) { let d = r - x0@b; } else { unit };'
    if kind=='ptr': ini,last,use='m0',('m1' if bad else 'm0'),'let z = loan_read(u0) { |l| unit };'; return None
    d,sh=CH(nm,ini,last,0)
    if merge=='loop': body=f'loop (i = u8(0)) {{ if (i >= n) {{ break unit; }} else {{ unit }}; {use} {sh} continue(i + u8(1)); }};'
    if merge=='nested': body=f'loop (j = u8(0)) {{ if (j >= n) {{ break unit; }} else {{ unit }}; loop (i = u8(0)) {{ if (i >= n) {{ break unit; }} else {{ unit }}; {use} {sh} continue(i + u8(1)); }}; continue(j + u8(1)); }};'
    if merge=='outer': body=f'loop (j = u8(0)) {{ if (j >= n) {{ break unit; }} else {{ unit }}; {use} loop (i = u8(0)) {{ if (i >= u8(1)) {{ break unit; }} else {{ unit }}; {sh} continue(i + u8(1)); }}; continue(j + u8(1)); }};'
    if merge=='after': body=f'loop (i = u8(0)) {{ if (i >= n) {{ break unit; }} else {{ unit }}; {sh} continue(i + u8(1)); }}; {use}'
    if merge=='if': body=f'if (n == u8(3)) {{ {sh*k} }} else {{ unit }}; {use}'
    return f'{decl}fn main() -> unit {{ unit }}\nexport(c) fn go(p: u8, q: u8, r: u8, n: u8) -> u8 {{ {pre}{d}\n{body}\nu8(0) }}\n'
def one(j):
    t=prog(*j); f='/tmp/sp/k-%s.nl'%'-'.join(map(str,j)); open(f,'w').write(t); o=[]
    for v in V:
        r=subprocess.run([v,'--check',f],capture_output=True,text=True); e=r.stderr
        o.append('ok' if not r.returncode else [x for x in e.split('[')[1:]][0].split(']')[0])
    return j,o
js=list(itertools.product(('bool','num','sum','tag','arr','pair'),('loop','nested','outer','after','if'),(1,2,3,5,8),(0,1)))
T={}
with ThreadPoolExecutor(2) as x:
    for (k,m,n,b),o in x.map(one,js): T.setdefault((k,m,b),{}).setdefault(tuple(o),[]).append(n)
for k,v in T.items(): print(*k,v)
