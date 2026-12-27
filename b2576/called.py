import sys,runpy,subprocess,collections,random
from concurrent.futures import ThreadPoolExecutor
R=runpy.run_path('/home/user/NewLang_Compiler/tests/p2576/random_programs.py')
def one(s):
    t=R['Program'](s).text(); out=[]
    for k,m,c in random.Random(s).sample(R['INPUTS'],4):
        q=subprocess.run([sys.argv[1],'--check','/dev/stdin'],input=t+f"fn call() -> unit {{ let g = work(usize({k}), usize({m}), {'true' if c else 'false'}); unit }}\n",capture_output=True,text=True)
        out.append('internal' if 'internal' in q.stderr else 'ok' if q.returncode==0 else q.stderr.split('[')[1].split(']')[0])
    return s,out
C=collections.Counter();e=[]
with ThreadPoolExecutor(2) as x:
    for s,o in x.map(one,range(int(sys.argv[2]),int(sys.argv[2])+int(sys.argv[3]))):
        C.update(o)
        if 'internal' in o:e.append(s)
print(C,e[:5])
