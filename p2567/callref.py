import sys,subprocess; sys.path.insert(0,'/tmp/w/l'); from loopsum import make
from emitloop import P
for s in map(int,sys.argv[1:]):
    src,_=make(s); ty='i8' if 'a: i8' in src else 'u8'
    for a,b,c in P[s%7::17]:
        t=src[:src.index('fn main')]+f'fn main() -> unit {{ let r = f({ty}({a}), {ty}({b}), {ty}({c})); unit }}\n'
        r=[subprocess.run([f'/tmp/b/{z}','--check','/dev/stdin'],input=t,capture_output=True,text=True) for z in ('s7','s6','main18')]
        if r[0].returncode:
            print(s,(a,b,c),[q.stderr[:60].strip() for q in r]); 
            col=int(r[0].stderr.split(':')[2].split('-')[0]); print('   ...',t[max(0,col-330):col-1],'<<HERE>>',t[col-1:col+20]); break
