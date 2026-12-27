"""deadarm.py NEWLANGC FROM TO [alias]: put a division by zero into one arm of a random program (deadrand.gen).
One arm gets a subtraction that would wrap. Accepted means that the compiler shows that nothing enters the arm; then the C is run, with overlapping references too."""
import sys,re,random,collections,subprocess,tempfile,os
sys.path.insert(0,'/tmp/w/F/f2570/unreachable')
from deadrand import gen
from concurrent.futures import ProcessPoolExecutor
def one(a):
    x,s,al=a; t=gen(s,al); r=collections.Counter(); bad=[]
    P=[m.end()-len('; unit') for m in re.finditer(r'let v\d+[te] = u8\([12]\); unit',t)]
    random.Random(s).shuffle(P)
    for p in P[:6]:
        u=(t[:p]+' - zz'+t[p:]).replace('n: u8) -> unit {{'.replace('{{','{'),'n: u8, zz: u8) -> unit {'); u=re.sub(r'(f\((?:[\w@]+, )+sp, usize\(\d\), usize\(\d\), u8\(\d\))\)',r'\1, u8(200))',u)
        D=u[:u.index('fn main')]+'fn main() -> unit { unit }\n'
        q=subprocess.run([x,'--check','/dev/stdin'],input=D,capture_output=True,text=True,errors='replace')
        if q.returncode: r['definition refused '+(re.search(r'\[([\w-]+)\]',q.stderr) or [0,q.stderr[-60:]])[1]]+=1; continue
        r['definition accepted']+=1
        with tempfile.TemporaryDirectory() as d:
            q=subprocess.run([x,'--check','/dev/stdin'],input=u,capture_output=True,text=True,errors='replace')
            if q.returncode: r['calls refused '+(re.search(r'\[([\w-]+)\]',q.stderr) or [0,q.stderr[-60:]])[1]]+=1; continue
            open(d+'/a.nl','w').write(t[:p]+'; assert(false)'+t[p:])
            q=subprocess.run([x,'--emit-c17-to',d+'/a.c',d+'/a.nl'],capture_output=True,text=True,errors='replace')
            if q.returncode: r['no C '+q.stderr[-60:]]+=1; continue
            q=subprocess.run(['gcc-14','-w','-std=c17','-O0','-fsanitize=undefined','-fno-sanitize-recover=all',d+'/a.c','-o',d+'/a'],capture_output=True,text=True)
            if q.returncode: r['cc']+=1; continue
            q=subprocess.run([d+'/a'],capture_output=True)
            r['accepted, ran' if q.returncode==0 else '!!!']+=1
            if q.returncode: bad.append((s,p,q.stderr[-100:]))
    return r,bad
if __name__=='__main__':
    x,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); C=collections.Counter(); B=[]
    with ProcessPoolExecutor(4) as ex:
        for r,bad in ex.map(one,[(x,s,len(sys.argv)>4) for s in range(a,b)],chunksize=4): C+=r; B+=bad
    print(C.most_common(8)); print(B[:5])
