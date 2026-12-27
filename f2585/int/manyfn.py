# 関数を上限（1,024個）の前後まで宣言し、番号の大きい関数を使い回す。範囲外の読み書きを探す（PR 2588 c7f100ce）
#   python3 manyfn.py UBSanの版 ASanの版   （約2分。1025個は P3-RESOURCE-LIMIT で断るのが正しい）
import subprocess,sys,os
U,A=sys.argv[1:3]   # UBSanの版 ASanの版
def shapes(n):
    k=n-1
    yield '1つずつ呼ぶ輪でない鎖',''.join(f'fn f{i}(n: usize) -> usize {{ '+(f'f{i+1}(n)' if i<min(k-1,20) else 'n')+' }\n' for i in range(k))+'fn main() -> unit { let a = f0(usize(1)); let b = f0(usize(1)); unit }\n'
    yield '後ろの関数を2回ずつ',''.join(f'fn f{i}() -> usize {{ usize({i}) }}\n' for i in range(k))+f'fn main() -> unit {{ let a = f{k-1}(); let b = f{k-1}(); let c = f{k-2}(); let d = f0(); assert(b == usize({k-1})); unit }}\n'
    yield '前に宣言した関数が、後ろを使い回す',f'fn g() -> usize {{ let a = f{k-2}(); let b = f{k-2}(); if (a == b) {{ a }} else {{ b }} }}\n'+''.join(f'fn f{i}() -> usize {{ usize({i}) }}\n' for i in range(k-1))+f'fn main() -> unit {{ let a = g(); let b = g(); let c = f{k-2}(); unit }}\n'
    yield '公開する関数','\n'.join(f'export(c) fn e{i}(n: usize) -> usize {{ '+(f'e{i+1}(n)' if i>n-8 and i<n-1 else 'n')+' }' for i in range(n))+'\n'
from concurrent.futures import ThreadPoolExecutor
def one(a):
    n,nm,t,k,w=a; d=f'/tmp/m_{n}_{hash(nm)%9999}_{w}'; open(d+'.nl','w').write(t)
    q=subprocess.run([k,'--emit-c-library',d,d+'.nl'] if '公開' in nm else [k,d+'.nl'],capture_output=True,text=True); e=q.stderr
    return n,nm,w,'異常 '+[l for l in e.split('\n') if 'runtime error' in l or 'ERROR: Addr' in l][0][:140] if 'runtime error' in e or 'AddressSan' in e else (q.returncode,e[e.find('[')+1:e.find(']')])
J=[(n,nm,t,k,w) for n in(1020,1024,1025) for nm,t in shapes(n) for k,w in((U,'UBSan'),(A,'ASan'))]
with ThreadPoolExecutor(4) as p:
    for r in p.map(one,J): print(*r,flush=True)
