import subprocess,itertools
B='/home/user/w/d18/'
def t(name,src):
    open('/tmp/n2.nl','w').write(src+'\nfn main() -> unit { unit }\n')
    o=[]
    for b in ('b21','stat'):
        p=subprocess.run([B+b+'/newlangc','--check','/tmp/n2.nl'],capture_output=True,text=True,env={'NF':'1'}); o.append((p.returncode,p.stderr.count('NOTFOUND'),p.stderr.count('UNENTERED-ARM'),p.stderr[-150:] if p.returncode else ''))
    print(name,o)
L=lambda brk,cont,ret,res,use,cond='c':f'''fn t(c: bool, n: usize) -> usize {{
    if ({cond}) {{
        let k = loop (i = usize(0)) {{
            {ret}
            if ({brk}) {{ break {res}; }} else {{ unit }};
            continue({cont});
        }};
        {use}
    }} else {{ usize(0) }}
}}'''
R='if (n == usize(0)) { return usize(0); } else { unit };'
for brk,cont,res,use in itertools.product(('i == usize(1)','usize(0) < i','usize(1) <= i','n < n'),('i','i / usize(2)'),('i','usize(0)'),('usize(9) / k','usize(3) - usize(4)','k - usize(9)','usize(0) - usize(1)')):
    t(f'{brk}|{cont}|{res}|{use}',L(brk,cont,R,res,use))
print('====')
for cond in ('c','usize(3) <= n','n == usize(3)','!c'):
  for ret in (R,'if (n <= i) { return usize(0); } else { unit };'):
    for use in ('usize(9) / k','k - usize(9)','let y = k - usize(9); y'):
        t(f'{cond}|{ret[:12]}|{use}',L('i == usize(1)','i',ret,'i',use,cond))
