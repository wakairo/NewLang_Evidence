"""--check のCPU時間（最小値）を、コンパイラを交互に替えて測る。他に何も走らせないこと。
使い方: time.py 回数 一覧 main 1本目 統合版 > 表（ミリ秒）"""
import os,subprocess,sys
n=int(sys.argv[1]); fs=open(sys.argv[2]).read().split(); cs=sys.argv[3:]
def one(c,f):
    p=subprocess.Popen([c,"--check",f],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    _,s,u=os.wait4(p.pid,0); return (u.ru_utime+u.ru_stime)*1e3,os.waitstatus_to_exitcode(s)
for f in fs:
    b=[1e9]*len(cs); r=[0]*len(cs)
    for _ in range(n):
        for i,c in enumerate(cs): t,r[i]=one(c,f); b[i]=min(b[i],t)
    print(f,*(f"{x:.2f}" for x in b),*r,sep="\t",flush=True)
