# N renamed copies of one ordinary program: time and memory against lines
import re,subprocess,sys,os,time,resource
from concurrent.futures import ThreadPoolExecutor
src=open(sys.argv[1]).read(); tag=sys.argv[2]; bs=sys.argv[3:]
src=re.sub(r'fn main\(\)[^\n]*(\n(?!fn|struct|sum|export|//).*)*','',src)
names=set(re.findall(r'(?:fn|struct|sum) (\w+)',src))
def copy(i): return re.sub(r'\b('+'|'.join(names)+r')\b',lambda m:m[0]+('X' if m[0][0].isupper() else 'x')+str(i),src)
for n in(1,2,4,8,16):
    f=f'/tmp/w/sc_{tag}_{n}.nl'; s='\n'.join(copy(i) for i in range(n))+'\nfn main() -> unit { unit }\n'; open(f,'w').write(s)
    for b in bs:
        t=time.time();p=subprocess.Popen(['timeout','40',f'/tmp/b-{b}/newlangc',f],stderr=subprocess.PIPE,stdout=subprocess.DEVNULL)
        e=p.stderr.read().decode();_,st,ru=os.wait4(p.pid,0);m=re.search(r'\[([A-Z0-9-]+)\]',e)
        print(tag,'lines',s.count('\n'),b,'OK' if st==0 else (m[1] if m else e[:100] or st),f'{time.time()-t:.2f}s {ru.ru_maxrss//1024}MB',flush=True)
