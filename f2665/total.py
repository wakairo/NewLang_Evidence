"""公開の集合の `--check` の合計時間と、1秒以上・100MB以上の物の比。python3 total.py 基準 候補 間引き  （1本ずつ交互に、1並列）"""
import os,sys,time
A,B,N=sys.argv[1],sys.argv[2],int(sys.argv[3]); fs=[d+'/'+f for d in('/tmp/trk','/tmp/pool') for f in sorted(os.listdir(d))][::N]
def go(k,f):
    p=os.fork()
    if not p:
        n=os.open('/dev/null',1); os.dup2(n,1); os.dup2(n,2); os.execv(k,[k,'--check',f])
    _,s,u=os.wait4(p,0); return u.ru_utime+u.ru_stime,u.ru_maxrss/1024
T=[0,0]; big=[]
for i,f in enumerate(fs):
    r=[go(k,f) for k in((A,B) if i%2 else (B,A))]; a,b=r if i%2 else r[::-1]; T[0]+=a[0]; T[1]+=b[0]
    if max(a[0],b[0])>=1 or max(a[1],b[1])>=100: big.append((b[0]/a[0],b[1]/a[1],a,b,f))
print(len(fs),'本 合計 %.1f秒 → %.1f秒 %.3f倍'%(T[0],T[1],T[1]/T[0]),'重い物',len(big))
print('時間の比の最大',max(big,default=None)); print('メモリの比の最大',max(big,key=lambda x:x[1],default=None))
