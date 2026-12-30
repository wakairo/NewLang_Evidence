import subprocess,time,resource,sys
P='/tmp/ev/advisor-probes/compiler-c7881021/'
for d in('own','heap'):
    s=open(P+d+'/00_base.nl').read();h=s[:s.index('fn main()')]
    for n in(1,2,3,4,6,8,10,12):
        b='fn main() -> unit {\n'+''.join(f'let c{i} = open_letter(u8(5));\n' for i in range(n))+''.join(f'let n{i} = close_letter(c{i}); assert(n{i} == u8(5) || n{i} == u8(0));\n' for i in reversed(range(n)))+'}\n'
        open('sc.nl','w').write(h+b);T=[]
        for _ in range(3):
            t=time.time()
            try:p=subprocess.run(['0a4864c9/b/newlangc','--check','sc.nl'],capture_output=True,text=True,timeout=15);T.append(time.time()-t);r=p.returncode
            except subprocess.TimeoutExpired: T.append(15);r='TO';break
        print(d,n,r,round(min(T)*1000,1),'ms',p.stderr[:120] if r else '',flush=True)
