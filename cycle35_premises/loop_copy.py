import subprocess,json
F='fn pick(a: usize, b: usize) -> usize { loop (k = a, i = u8(0)) { if (i < u8(1)) { continue(%s, i + u8(1)); } else { break k; } } }\n'
G=lambda x,y:'export(c) fn go(x: usize, y: usize) -> u8 { let t = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)}; if (x < usize(4)) { if (y < usize(%d)) { let k = pick(x, y); loan_read(t) { |r| read(element(array_span(r), k)) } } else { u8(0) } } else { u8(0) } }\nfn main() -> unit { unit }\n'%y
# 持ち主のくり返し: HeapArray の代わりに、ptr の持ち主と数を一緒に取り替える
C={}
for nm,via in(('取替え後の値','b'),('取替えない値','k')):
    C[nm+' 正 y<4']=F%via+G(0,4)
    C[nm+' 誤 y<5']=F%via+G(0,5)
H='''struct Node { v: u8 }
struct O { at: ptr<Node>, mem: Allocation, life: LifetimeDomain, n: usize }
fn swap(a: O, b: O) -> O { let O { at, mem, life, n } = a; let e = loan_exclusive_read(life) { |z| destroy(at, z) }; let w = erase_slot<Node>(e); deallocate(mem, w); finalize_domain(life); b }
'''
for n,t in C.items():
    open('a.nl','w').write(t); o=[]
    for b in('/tmp/c3g','/tmp/nb2'):
        p=subprocess.run([b,'--check','a.nl'],capture_output=True,text=True); o.append((p.returncode,p.stderr.split(']')[0][-40:]))
    r=subprocess.run(['/tmp/c3g','--audit-summaries','a.nl'],capture_output=True,text=True).stdout.split('\n')
    rel=[json.loads(l).get('relations') for l in r if '"function"' in l or '"relations"' in l]
    print(n,o,rel)
