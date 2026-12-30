import subprocess,resource,time,re
T='struct Claim { data: HeapArray<u8>, seal: u8 }\nsum Cabinet { Vacant, Sealed(Claim), }\n'
src=open('/home/user/n/heap/00_base.nl').read();hp=src[:src.index('fn main()')]
own=open('/home/user/n/own/00_base.nl').read();op=own[:own.index('fn main()')]
def alive(n): return 'fn main() -> unit {\n'+''.join(f' let c{i} = open_letter(u8(5));\n' for i in range(n))+''.join(f' let n{i} = close_letter(c{i}); assert(n{i} == u8(5) || n{i} == u8(0));\n' for i in reversed(range(n)))+'}\n'
def seq(n): return 'fn main() -> unit {\n'+''.join(f' let c{i} = open_letter(u8(5)); let n{i} = close_letter(c{i}); assert(n{i} == u8(5) || n{i} == u8(0));\n' for i in range(n))+'}\n'
def m(n,s):
    f='/tmp/p/sc.nl';open(f,'w').write(s)
    r=subprocess.run(['bash','-c',f'TIMEFORMAT=%R; /usr/bin/env python3 -c "import subprocess,resource,time;t=time.time();p=subprocess.run([\'/tmp/b-new/newlangc\',\'--check\',\'{f}\'],capture_output=True,text=True,timeout=20);u=resource.getrusage(resource.RUSAGE_CHILDREN);import re;print(p.returncode,round(time.time()-t,3),\'s\',u.ru_maxrss//1024,\'MB\',re.findall(r\'\\[([A-Z0-9-]+)\\]\',p.stderr)[:1])"'],capture_output=True,text=True)
    print(n,(r.stdout.strip() or r.stderr.strip()[-80:]),flush=True)
for n in (1,2,3,4,6,8,10,12): m(f'heap alive {n}',hp+alive(n))
for n in (1,2,4,8,16): m(f'heap seq {n}',hp+seq(n))
for n in (1,2,3): m(f'own alive {n}',op+alive(n))
for n in (1,2,4,8,16): m(f'own seq {n}',op+seq(n))
