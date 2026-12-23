import subprocess,time
def t(src,n):
    open('/tmp/ev/r4/c.nl','w').write(src); r=[]
    for c in('/tmp/b/newlangc','/tmp/nb/newlangc'):
        a=time.time()
        try: q=subprocess.run([c,'/tmp/ev/r4/c.nl'],capture_output=True,text=True,timeout=60); m=str(q.returncode)+q.stderr[:90].replace('/tmp/ev/r4/','')
        except subprocess.TimeoutExpired: m='TIMEOUT'
        r.append('%.2fs %s'%(time.time()-a,m.strip()))
    print(n,r)
L="loop (i = usize(0)) {{ if (i < k) {{ {b} continue(i + usize(1)); }} else {{ break unit; }} }};"
for d in(1,2,3,4,5,6,7):
    s="fn g0(r: ref<write,u8>, x: u8, k: usize) -> unit { store(r, x) }\n"
    for j in range(1,d+1): s+=f"fn g{j}(r: ref<write,u8>, x: u8, k: usize) -> unit {{ "+L.format(b=f"g{j-1}(r, x, k);")+" unit }\n"
    s+=f"fn main() -> unit {{ let a = u8(1); loan_write(a) {{ |r| g{d}(r, u8(3), usize(2)) }}; unit }}\n"; t(s,'chain%d'%d)
for n in(20,50,100,200):
    s="fn main() -> unit { let k = usize(3); "+''.join(f"let v{j} = u8({j%200}); " for j in range(n))+L.format(b=''.join(f"loan_write(v{j}) {{ |r| store(r, v{(j+1)%n}) }}; " for j in range(n)))+" unit }\n"; t(s,'places%d'%n)
for n in(5,10,20,40):
    s="fn main() -> unit { let k = usize(3); let v = u8(1); "+(L.format(b="loan_write(v) { |r| store(r, u8(7)) };")+" ")*n+" unit }\n"; t(s,'seq%d'%n)
