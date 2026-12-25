"""差し替えた4つのプログラムの、全体のCPU時間。ほかに何も走らせずに測る。"""
import json,subprocess,os
C={'wc -Lmw':['wc','-Lmw','/tmp/sp/u.txt'],'unexpand -a':['unexpand','-a','/tmp/sp/u.txt'],'fold -w20':['fold','-w20','/tmp/sp/u.txt'],'factor':['factor']+[str(10**15+7*i) for i in range(6000)]}
V=['orig','csep','pank','orig.lto','csep.lto','pank.lto','orig']; R={}
def one(v,a):
    p=subprocess.Popen(['taskset','-c','1','/tmp/sp/%s/%s'%(v,a[0])]+a[1:],env={'LC_ALL':'C.UTF-8'},stdout=subprocess.DEVNULL); _,s,u=os.wait4(p.pid,0); assert s==0; return u.ru_utime+u.ru_stime
for k in range(28):
    for n,a in C.items():
        for j in range(7):
            i=(j+k)%7; R.setdefault(n,{}).setdefault(i,[]).append(one(V[i],a))
json.dump(R,open('/tmp/sp/raw.json','w'))
q=lambda x:sum(sorted(x)[:7])/7
for n in C:
    r=[q(R[n][i]) for i in range(7)]; b=(r[0]+r[6])/2
    print(f'| {n} | {b*1000:.0f} ms | {r[1]/b:.2f} | {r[2]/b:.2f} | {r[4]/r[3]:.2f} | {r[5]/r[3]:.2f} | {r[6]/r[0]:.2f} |')
