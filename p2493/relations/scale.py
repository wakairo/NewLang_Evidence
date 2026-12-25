import subprocess,time,sys
def prog(body): return 'fn see(x: u8) -> unit { unit }\nfn f(a: ref<read,Array<u8,8>>, off: usize, i: usize, w: usize, c: bool, d: bool) -> unit {\n let s = array_span(a);\n if (off <= usize(8)) {\n'+body+' if (i < v) { see(read(element(s, off + i))) } else { unit } } else { unit }\n}\nfn main() -> unit { unit }\n'
def chain(k,inner):
    b=' let x0 = usize(8) - off;\n'+''.join(f' let x{j+1} = if ({"c" if j%2 else "d"}) {{ x{j} }} else {{ usize(0) }};\n' for j in range(k))
    return prog(f' let v = if (c) {{ {b} x{k} }} else {{ usize(0) }};\n' if inner else b+f' let v = x{k};\n')
def nest(k):
    e='usize(8) - off'
    for j in range(k): e=f'if (i < usize({j})) {{ let y{j} = {e}; y{j} }} else {{ usize(0) }}'
    return prog(f' let v = {e};\n')
def both(k):
    e='usize(8) - off'
    b=''
    for j in range(k): b+=f' let o{j} = if (c) {{ Option<usize>::Some({"usize(8) - off" if not j else f"z{j-1}"}) }} else {{ Option<usize>::None }}; let z{j} = match o{j} {{ None => {{ usize(0) }}, Some(q{j}) => {{ q{j} }}, }};\n'
    return prog(b+f' let v = z{k-1};\n')
for n,g in (('chain',lambda k:chain(k,0)),('inner',lambda k:chain(k,1)),('nest',nest),('opts',both)):
    for k in (2,4,8,12,16,24):
        open('/tmp/s.nl','w').write(g(k)); o=[]
        for b in sys.argv[1:]:
            t=time.time()
            try: q=subprocess.run([f'/home/user/w/{b}/newlangc','--check','/tmp/s.nl'],capture_output=True,text=True,timeout=20); o.append((q.returncode,q.stderr[10:].split(']')[0][-28:],round(time.time()-t,2)))
            except subprocess.TimeoutExpired: o.append('TIMEOUT')
        print(n,k,*o,flush=True)
        if 'TIMEOUT' in o: break
