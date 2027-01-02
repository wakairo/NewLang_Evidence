"""新しく通る本を、Pの書換え（runarm35.py）で基準が受理するかで説明し、作ったCを動かす。usage: why35.py 基準 候補 モジュール 種…"""
import sys,importlib,subprocess,os,re
A,B,MO,*S=sys.argv[1:]; sys.argv=['x',A,B]; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H]
M=importlib.import_module(MO); import line35,deadarm35,runarm35
def swap(p):   # after35 の、2つの ptr を入れ替えて3回回すくり返しを開く
    def f(m):
        n,x,y,e=m.groups(); s='{ '
        for i in range(3): a,c=(x,y) if i%2==0 else (y,x); s+=f'let t{n}z{i} = '+re.sub(rf'\bb{n}\b',c,re.sub(rf'\ba{n}\b',a,e))+'; '
        return s+f't{n}z2 }}'
    def g(m): n,e=m.groups(); return '{ '+''.join(f'let t{n}z{i} = {e}; ' for i in range(2))+f't{n}z1 }}'
    p=re.sub(r'loop \(ix(\w+) = u8\(0\), v\1 = u8\(0\)\) \{ if \(ix\1 < u8\(2\)\) \{ let t\1 = (.*?); continue\(ix\1 \+ u8\(1\), t\1\); \} else \{ break v\1; \} \}',g,p)
    return re.sub(r'loop \(a(\w+) = (\w+), b\1 = (\w+), ix\1 = u8\(0\), v\1 = u8\(0\)\) \{ if \(ix\1 < u8\(3\)\) \{ let t\1 = (.*?); continue\(b\1, a\1, ix\1 \+ u8\(1\), t\1\); \} else \{ break v\1; \} \}',f,p)
ck=lambda k,p: subprocess.run([k,'--check','/dev/stdin'],input=p,capture_output=True,text=True)
for s in map(int,S):
    p=M.prog(s); e=ck(A,p).stderr.split('\n')[0]
    if not ck(A,deadarm35.rewrite(p)).returncode: w='1 Noneの腕を消す'
    elif not ck(A,swap(runarm35.unroll(p))).returncode: w='1 くり返しを開く'
    else: x=runarm35.main_way(A,swap(runarm35.unroll(p))); w='1 動かない腕' if x[0]!='!' else '× '+x
    c=subprocess.run([B,'/dev/stdin'],input=line35.callable_main(p),capture_output=True,text=True)
    print(s,e[:110],'|',w,'| 動かす',line35.run(line35.callable_main(p),c.stdout) if not c.returncode else c.stderr[:80])
