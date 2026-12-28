"""5点の線（#2615）の時間とメモリ。python3 peak.py 基準 候補 ファイル…（1本ずつ、2回の速い方。--jobs N で並べる。--c でCの生成まで）
比が1.2倍を超え差が0.2秒以上、または増えたメモリが256 MBを超え1.2倍を超える物に ← を付ける"""
import sys,subprocess,os
from concurrent.futures import ThreadPoolExecutor
v=sys.argv[1:]; J=1; F=['--check']
if '--jobs' in v: i=v.index('--jobs'); J=int(v[i+1]); del v[i:i+2]
if '--c' in v: v.remove('--c'); F=[]
def run(k,f):
    p=subprocess.Popen([k,*F,f],stdout=-3,stderr=-3); _,s,u=os.wait4(p.pid,0); p.returncode=0; return u.ru_utime+u.ru_stime,u.ru_maxrss/1024,s>>8 if not s&127 else -(s&127)
def one(f): return f,[min((run(k,f) for _ in range(2)),key=lambda x:x[0]) for k in v[:2]]
T=[0,0]; n=bad=0; W=[]
with ThreadPoolExecutor(J) as e:
    for f,(a,b) in e.map(one,v[2:]):
        T[0]+=a[0]; T[1]+=b[0]; n+=1; t=b[0]>1.2*a[0] and b[0]-a[0]>.2; m=b[1]>1.2*a[1] and b[1]>256; W.append((b[0]/max(a[0],.02),f,a,b,t or m or a[2]!=b[2])); bad+=t or m or a[2]!=b[2]
for r,f,a,b,x in sorted(W,key=lambda q:-q[3][0])[:int(os.environ.get('TOP','25'))]+[q for q in W if q[4] and n>25]: print(f'{os.path.basename(f):32} {a[0]:6.2f}→{b[0]:6.2f}秒 {r:5.2f}倍 {a[1]:6.0f}→{b[1]:6.0f}MB 終了{a[2]}/{b[2]}',' ←' if x else '')
print(n,'本 計',*[round(x,1) for x in T],'秒 線を超えた物',bad)
