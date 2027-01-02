#!/usr/bin/env python3
"""#2713 の軸：bool の条件の中にある、数えるくり返しの結果を、呼ぶ側が配列の番号に使う乱数。正解は全部の入力を Python でまねて付ける。
usage: boolloop36.py 種 本数 コンパイラ…｜show 種　　誤受理は版ごとに数える（基準と比べない）"""
import sys,random,subprocess,collections,os,tempfile
from concurrent.futures import ThreadPoolExecutor
CO={'b':lambda b,d,c:b,'!b':lambda b,d,c:not b,'b && d':lambda b,d,c:b and d,'b || d':lambda b,d,c:b or d,'c < u8(4)':lambda b,d,c:c<4}
def make(seed):
    r=random.Random(seed); P=dict(enc=r.choice([None]+list(CO)),side=r.random()<.7,s=r.choice([0,0,1]),lim=r.choice([1,2,2,3,4]),step=r.choice([1,1,2]),down=r.random()<.2,
      ic=r.choice(['c == u8(3)','b','d','c > i','!b']),ret=r.choice([9,9,3,'i','c%4','i+1']),where=r.choice(['cont','stop','stop','stop']),brk=r.choice([2,0,'i','i+1']),out=r.choice([2,1,3]),use=r.choice(['store','val','val']),
      call=r.choice(['b, d, c','b, d, c','true, d, c','b, true, c','false, d, c','b, b, c','!b, d, c','b, d, u8(3)']),L=r.choice([4,4,3,5]),again=r.random()<.3,ty=r.choice(['u8','usize','u16']))
    return P
IC={'c == u8(3)':lambda b,d,c,i:c==3,'b':lambda b,d,c,i:b,'d':lambda b,d,c,i:d,'c > i':lambda b,d,c,i:c>i,'!b':lambda b,d,c,i:not b}
def ev(x,c,i): return x if isinstance(x,int) else {'i':i,'i+1':i+1,'c%4':c%4}[x]
def f(P,b,d,c):
    if P['enc'] is None or CO[P['enc']](b,d,c)==P['side']:
        i=P['lim'] if P['down'] else P['s']
        while True:
            go=(i>0) if P['down'] else (i<P['lim']); leave=IC[P['ic']](b,d,c,i)
            if go:
                if P['where']=='cont' and leave: return ev(P['ret'],c,i)
                i=i-1 if P['down'] else i+P['step']
            else:
                if P['where']=='stop' and leave: return ev(P['ret'],c,i)
                v=ev(P['brk'],c,i); break
        return v
    return P['out']
def text(P):
    T=P['ty']; n=lambda k:f'{T}({k})'; x=lambda e:n(e) if isinstance(e,int) else {'i':'i','i+1':f'i + {n(1)}','c%4':'c % '+n(4)}[e]
    ic=P['ic'].replace('u8',T); lv=f'if ({ic}) {{ return {x(P["ret"])}; }} else {{ unit }}; '; A=lv if P['where']=='cont' else ''; B=lv if P['where']=='stop' else ''
    cond=f'i > {n(0)}' if P['down'] else f'i < {n(P["lim"])}'; nx=f'i - {n(1)}' if P['down'] else f'i + {n(P["step"])}'
    lp=f'loop (i = {n(P["lim"] if P["down"] else P["s"])}) {{ if ({cond}) {{ {A}continue({nx}); }} else {{ {B}break {x(P["brk"])}; }} }}'
    enc=P['enc'] and P['enc'].replace('u8',T)
    body=lp if not enc else f'if ({enc}) {{ {lp} }} else {{ {n(P["out"])} }}' if P['side'] else f'if ({enc}) {{ {n(P["out"])} }} else {{ {lp} }}'
    if P['use']=='store': body='let e = '+body+'; e'
    call=P['call'].replace('u8',T)
    return f'''fn f(b: bool, d: bool, c: {T}) -> {T} {{ {body} }}
fn go(b: bool, d: bool, c: {T}) -> u8 {{ {"let w = f(b, d, c); " if P["again"] else ""}let v = f({call}); let a = Array<u8, {P["L"]}> {{ {", ".join(["u8(0)"]*P["L"])} }};
  loan_read(a) {{ |s| read(element(array_span(s), usize(v))) }} }}
fn main() -> unit {{ unit }}
'''.replace('c: i32) -> u8 {','c: i32) -> u8 {')
def bad(P):
    for b in(False,True):
        for d in(False,True):
            for c in range(0,12):
                a={'true, d, c':(True,d,c),'b, true, c':(b,True,c),'false, d, c':(False,d,c),'b, b, c':(b,b,c),'!b, d, c':(not b,d,c),'b, d, u8(3)':(b,d,3)}.get(P['call'],(b,d,c))
                if f(P,*a)>=P['L']: return True
    return False
def main():
    A=sys.argv[1:]
    if A[0]=='show': P=make(int(A[1])); print(P,'悪' if bad(P) else '良'); print(text(P)); return
    S=range(int(A[0]),int(A[0])+int(A[1])); V=A[2:]; T=tempfile.mkdtemp(dir='/dev/shm')
    def one(s):
        P=make(s); p=f'{T}/{s}.nl'; open(p,'w').write(text(P)); o=[]
        for c in V:
            q=subprocess.run([c,'--check',p],capture_output=True,text=True); o.append('受理' if q.returncode==0 else q.stderr.split('[')[1].split(']')[0] if '[' in q.stderr else 'code%d'%q.returncode)
        os.unlink(p); return s,bad(P),o
    with ThreadPoolExecutor(os.cpu_count()) as e: Z=list(e.map(one,S))
    os.rmdir(T)
    for j,c in enumerate(V):
        W=[s for s,b,o in Z if b and o[j]=='受理']; L=[s for s,b,o in Z if not b and o[0]=='受理'!=o[j]]
        print(c,'!!! 誤受理',len(W),W[:6],'失う良',len(L),L[:5],'新しい良',sum(not b and o[j]=='受理'!=o[0] for s,b,o in Z),collections.Counter(('悪' if b else '良',o[j]) for s,b,o in Z).most_common(8))
main()
