import sys; N,A,Z=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); sys.argv=['x','','','0','0']
exec(open('/tmp/ev/f/fuzz.py').read().split("if __name")[0])
import re
base=src
H="""fn rd(r: ref<read,u8>) -> u8 { read(r) }
fn wr(r: ref<write,u8>, v: u8) -> u8 { replace(r, v) }
fn wp(r: ref<write,u8>, v: u8) -> u8 { wr(r, v) }
fn wu(r: ref<write,usize>, v: usize) -> usize { replace(r, v) }
fn wa(r: ref<write,u8>, v: u8, c: bool) -> u8 { let o = rd(r); if (c) { store(r, v); return o; } else { store(r, v) }; o }
fn at(a: ref<read,Array<u8,4>>, k: usize) -> u8 { if (k < len(array_span(a))) { read(element(array_span(a), k)) } else { u8(0) } }
"""
def hsrc(g):
    t=base(g); r=random.Random(g.r.random()); f,rest=t.split('\nfn t',1)
    def w(m):
        a=m.group(0)
        if r.random()<.15: return a
        return a.replace('replace(', r.choice(['wr(','wp(']),1)
    f=re.sub(r'replace\((?:r\d+|w), (?:u8\(\d+\)|t\d+)\)',w,f)
    f=re.sub(r'replace\(ref_from_ptr\(write, p, s\d+\), u8\(\d+\)\)',w,f)
    f=re.sub(r'(?:wr|wp)\((.*?), (u8\(\d+\)|t\d+)\)',lambda m: f"wa({m[1]}, {m[2]}, c1)" if r.random()<.3 else m[0],f)
    f=re.sub(r'replace\((r\d+), (usize\(\d+\))\)',r'wu(\1, \2)',f)
    f=f.replace('read(ref_from_ptr(read','rd(ref_from_ptr(read')
    return H+f+'\nfn t'+rest
D={}
for tag,fn in(('d',base),('h',hsrc)):
    src=fn
    with ThreadPoolExecutor(4) as ex: D[tag]=list(ex.map(one,[(s,N,'x'+tag) for s in range(A,Z)]))
C=collections.Counter((a[1],a[3] if a[1]!='native' else '',b[1],b[3] if b[1]!='native' else '') for a,b in zip(D['d'],D['h']))
print('same',sum(v for k,v in C.items() if k[:2]==k[2:]))
for k,v in C.most_common():
    if k[:2]!=k[2:]: print(v,k,[a[0] for a,b in zip(D['d'],D['h']) if (a[1],b[1])==(k[0],k[2]) and b[3]==k[3]][:4])
print([r for r in D['h'] if r[1] in('UNSOUND','CCFAIL','WRONG')][:5])
