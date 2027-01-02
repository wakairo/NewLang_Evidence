"""2つの OneBacking の組を取り違えて返す関数（P4-ALLOCATION-MISMATCH）。定義だけの時と、呼ぶ時。呼ぶ悪い本は必ず断る。usage: swapalloc36.py newlangc…"""
import sys,re,subprocess
H='struct Node { k: u8 }\nfn free1(a: Allocation, r: Raw) -> unit { deallocate(a, r) }\n'.split('fn free1')[0]
O='let OneBacking { allocation: a1, raw: r1 } = x; let OneBacking { allocation: a2, raw: r2 } = y; '
ok=O+'deallocate(a1, r1); deallocate(a2, r2); unit'; sw=O+'deallocate(a2, r1); deallocate(a1, r2); unit'
F={'両方正しい':(0,ok,''),'取り違え':(1,sw,''),'腕で取り違え':(1,f'if (c) {{ {sw} }} else {{ {ok} }}',''),'else で取り違え':(1,f'if (c) {{ {ok} }} else {{ {sw} }}',''),'早い return で取り違え':(1,f'if (c) {{ {sw}; return unit; }} else {{ unit }}; {ok}'.replace('unit; return','return'),''),
 '深い関数で取り違え':(1,'g(x, y, c)',f'fn g(x: OneBacking, y: OneBacking, c: bool) -> unit {{ {sw} }}\n'),'深い関数の腕で取り違え':(1,'g(x, y, c)',f'fn g(x: OneBacking, y: OneBacking, c: bool) -> unit {{ if (c) {{ {sw} }} else {{ {ok} }} }}\n'),
 '片方だけ組み直す':(1,O+'let z = OneBacking { allocation: a1, raw: r2 }; let w = OneBacking { allocation: a2, raw: r1 }; let OneBacking { allocation: a3, raw: r3 } = z; let OneBacking { allocation: a4, raw: r4 } = w; deallocate(a3, r3); deallocate(a4, r4); unit','')}
def prog(b,h,mode):
    f=f'{H}{h}fn f(x: OneBacking, y: OneBacking, c: bool) -> unit {{ {b} }}\n'
    if mode=='定義だけ': return f+'fn main() -> unit { unit }\n'
    return f+f'export(c) fn go(c: bool) -> u8 {{ match try_allocate_one<Node>() {{ None => {{ u8(0) }}, Some(x) => {{ match try_allocate_one<Node>() {{ None => {{ let OneBacking {{ allocation, raw }} = x; deallocate(allocation, raw); u8(0) }}, Some(y) => {{ f(x, y, c); u8(1) }}, }} }}, }} }}\nfn main() -> unit {{ unit }}\n'
for K in sys.argv[1:]:
    n=0
    for name,(bad,b,h) in F.items():
        r=[]
        for m in('定義だけ','呼ぶ'):
            q=subprocess.run([K,'--check','/dev/stdin'],input=prog(b,h,m),capture_output=True,text=True); r.append((re.search(r'\[([A-Z0-9-]+)\]',q.stderr) or [0,'?'])[1] if q.returncode else '受理')
        n+=bad and r[1]=='受理'; print(name,'悪' if bad else '良',*r)
    print(K,'!!! 誤受理',n)
