"""新しく通る本を、Pの書換え（runarm35.py）で基準が受理するかで説明し、作ったCを動かす。usage: why35.py 基準 候補 モジュール 種…"""
import sys,importlib,subprocess,os
A,B,MO,*S=sys.argv[1:]; sys.argv=['x',A,B]; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H]
M=importlib.import_module(MO); import line35,deadarm35,runarm35
ck=lambda k,p: subprocess.run([k,'--check','/dev/stdin'],input=p,capture_output=True,text=True)
for s in map(int,S):
    p=M.prog(s); e=ck(A,p).stderr.split('\n')[0]
    if not ck(A,deadarm35.rewrite(p)).returncode: w='1 Noneの腕を消す'
    elif not ck(A,runarm35.unroll(p)).returncode: w='1 くり返しを開く'
    else: x=runarm35.main_way(A,runarm35.unroll(p)); w='1 動かない腕' if x[0]!='!' else '× '+x
    c=subprocess.run([B,'/dev/stdin'],input=line35.callable_main(p),capture_output=True,text=True)
    print(s,e[:110],'|',w,'| 動かす',line35.run(line35.callable_main(p),c.stdout) if not c.returncode else c.stderr[:80])
