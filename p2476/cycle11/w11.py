import re,subprocess,sys
B=sys.argv[1];T='/home/user/p2476/tests/p2199/fixtures/'
exec(open('/tmp/w/shapes_c.py').read())
C={}
for n in 'R0-false R0-true R1-else-false R1-else-true R1-then-false R1-then-true N2-raw-false N2-raw-true N2-typed-false N2-typed-true SHAPE-rebind'.split():
    s=open(T+n+'.nl').read();C[n]=re.sub(r'\bfn(\s+)main(\s*\(\s*\))',r'fn\1inner_entry\2',s)+'\nfn main() -> unit { inner_entry(); inner_entry(); unit }\n'
C['inline-if']=H+f"fn step() -> unit {{ {one(inline)} }}\nfn main() -> unit {{ step(); unit }}\n"
two=lambda st:lambda n:H+R0+f"fn step() -> unit {{ {carried(n,st)} }}\nfn main() -> unit {{ step(); unit }}\n"
for n in(1,2,3):C[f'chain{n}']=two(call)(n)
for n in(2,5,20):C[f'calls{n}']=H+R0+f"fn step() -> unit {{ {one(call)} }}\nfn main() -> unit {{ "+"step(); "*n+"unit }\n"
for k,s in C.items():
    open('/tmp/w/k.nl','w').write(s);r=[]
    for m in(['--check'],[]):
        p=subprocess.run([B,*m,'/tmp/w/k.nl'],capture_output=True,text=True);r.append((p.returncode,(re.findall(r'\[([A-Z][A-Z0-9-]+)\]:',p.stderr) or ['-'])[0]))
    print(k,*r)
