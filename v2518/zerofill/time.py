import os,subprocess,resource
runs=[l.rstrip('\n').split('|',1) for l in open('runs.sh') if l.strip() and not l.startswith(('#','gawk'))]
R={}
def one(c,so):
    p=subprocess.Popen(['taskset','-c','2','bash','-c','exec '+c],env=dict(os.environ,LC_ALL='C',LD_PRELOAD=os.path.abspath(so)),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    _,_,u=os.wait4(p.pid,0); return u.ru_utime+u.ru_stime
S=['plain.so','zero.so','plain.so']
for k in range(16):
    for n,c in runs:
        for j in range(3):
            i=(j+k)%3; R.setdefault((n,i),[]).append(one(c,S[i]))
q=lambda v:sum(sorted(v)[:4])/4
print('| 仕事 | そのまま CPU時間 | ゼロ埋め／そのまま | 同じもの同士 |')
for n,_ in runs:
    a,z,b=(q(R[n,i]) for i in range(3)); print(f'| {n} | {(a+b)*500:.0f} ms | {2*z/(a+b):.3f} | {a/b:.3f} |')
