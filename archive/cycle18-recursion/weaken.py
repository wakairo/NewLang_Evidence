"""each guard of the eleven programs taken away, alone: refused, or accepted and then run under ASan and UBSan"""
import sys,re,pathlib,subprocess,tempfile,random,collections
from concurrent.futures import ThreadPoolExecutor
import pank; from check import load; from measure import driver
C=sys.argv[1]; out=collections.Counter(); js=[]  # weaken.py COMPILER; PYTHONPATH: a folder with copies of check.py, measure.py and pank.py of cycle18-plain alone (its json.py hides Python's json)
for f in sorted((pathlib.Path(__file__).parent/'pank').glob('*.nl')):
    t=f.read_text(); m=load(f.with_suffix('.py'))
    for g in re.finditer(r'if \(((?:[^()]|\([^()]*(?:\([^()]*\))?[^()]*\))*)\) \{ (return [^;]*;|break [^;]*;) \} else \{ unit \};',t):
        js.append((f,m,g.start(),'whole',t[:g.start()]+t[g.end():]))
        parts=g[1].split(' || ')
        if len(parts)>1:
            for i in range(len(parts)): js.append((f,m,g.start(),parts[i],t[:g.start(1)]+' || '.join(parts[:i]+parts[i+1:])+t[g.end(1):]))
def one(j):
    f,m,at,what,t=j; w=pathlib.Path(tempfile.mkdtemp()); (w/'p.nl').write_text(t); line=t.count('\n',0,at)+1
    try: r=subprocess.run([C,'--emit-c-library',str(w/'lib'),str(w/'p.nl')],capture_output=True,text=True,timeout=60)
    except subprocess.TimeoutExpired: return f.stem,line,what,'compiler time'
    if r.returncode: return f.stem,line,what,'refused '+re.search(r'\[([A-Z0-9-]+)\]',r.stdout+r.stderr)[1]
    p=pank.Program(f.read_text()); d=driver(p,m,'lib.h')
    d=d.replace('int main(void){','#include <sys/wait.h>\n#include <unistd.h>\nint main(void){')
    calls=re.findall(r'\bc(\d+)\(\);',d[d.rindex('int main'):]); d=d[:d.rindex('int main')]+'int main(void){int odd=0;'+''.join(f'{{pid_t p=fork();if(!p){{alarm(4);c{k}();_exit(0);}}int s;waitpid(p,&s,0);if(WIFEXITED(s)&&WEXITSTATUS(s)==77){{odd++;}}}}' for k in calls)+'printf("%d sanitizer\\n",odd);return odd!=0;}'
    (w/'d.c').write_text(d)
    r=subprocess.run(['cc','-std=gnu17','-w','-O1','-g','-fsanitize=address,undefined','-fno-sanitize-recover=all','-I',str(w),str(w/'d.c'),str(w/'lib.c'),'-o',str(w/'x')],capture_output=True,text=True)
    if r.returncode: return f.stem,line,what,'cc '+r.stderr[:200]
    r=subprocess.run([str(w/'x')],capture_output=True,text=True,env={'ASAN_OPTIONS':'exitcode=77:detect_leaks=1','UBSAN_OPTIONS':'exitcode=77'})
    return f.stem,line,what,'accepted '+r.stdout.strip().splitlines()[-1]+(' '+r.stderr[:300] if r.returncode else '')
with ThreadPoolExecutor(3) as ex:
    for r in ex.map(one,js):
        k=r[3].split()[0]; out[k]+=1
        if k!='refused': print(*r)
print(len(js),dict(out))
