import os,sys,subprocess,resource,time
src=open('/home/user/c36/wordb/long.py').read().split("for k in(sys.argv")[0]; B=sys.argv[1:]; sys.argv=['x','a']; exec(src)
def go(b,a):
    t=time.time(); p=subprocess.Popen(a,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,text=True); e=p.stderr.read(); _,s,u=os.wait4(p.pid,0)
    return f'{u.ru_utime:.2f}s {u.ru_maxrss//1024}MB '+('ok' if s==0 else e.split('[')[1].split(']')[0] if '[' in e else str(s))
for k in '渡して返す 作り直す 1つを選ぶ 変種で返す くり返す関数 語Bで作って終える'.split():
    for m in (40,100):
        f=f'/tmp/lc.nl'; open(f,'w').write(prog(k,m)); print(k,m,[go(b,[b,'--emit-c17-to','/tmp/lc.c',f]) for b in B],flush=True)
