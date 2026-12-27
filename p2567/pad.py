"""Adds comparisons of other values around the statements of a program and asks again."""
import subprocess,sys,itertools,time
M=open('mid.nl').read()
O=[f"o{i}" for i in range(12)]
def pad(n):
    S="".join(f" assert({a} <= {b});" for a,b in list(itertools.combinations(O,2))[:n])
    return M.replace("hi: usize)","hi: usize"+"".join(f", {o}: usize" for o in O)+")").replace("    let half","   "+S+"\n    let half")
def sums(n):
    S="".join(f" let s{i} = {'o0' if not i else f's{i-1}'} / usize({i+2}); assert(s{i} <= {O[i%12]}); if (s{i} < {O[(i*5+1)%12]}) {{ unit }} else {{ unit }};" for i in range(n))
    return M.replace("hi: usize)","hi: usize"+"".join(f", {o}: usize" for o in O)+")").replace("    let half","   "+S+"\n    let half")
for f in (pad,sums):
  for n in (0,5,10,20,40,60):
    r=[]
    for z in sys.argv[1:]:
        t=time.time(); q=subprocess.run([z,"--check","/dev/stdin"],input=f(n),capture_output=True,text=True); r.append((q.stderr.split('[')[1].split(']')[0] if q.returncode else 'ok',round(time.time()-t,2)))
    print(f.__name__,n,r)
