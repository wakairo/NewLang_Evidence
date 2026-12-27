import subprocess,re,sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
R=Path('/home/user/w/wt_a'); C='/tmp/rs/b/newlangc'
fs=subprocess.run(['git','ls-files','-z','*.nl','*.pank'],cwd=R,capture_output=True,text=True).stdout.split('\0')[:-1]
src=(R/'tests/p2476/specialized/run.py').read_text(); ns={}
exec('import re\n'+src[src.index('def declared'):src.index('def watched')],ns)
W=Path('/tmp/covsrc'); W.mkdir(exist_ok=True)
J=[]
for i,f in enumerate(fs):
    t=(R/f).read_text(errors='replace'); J.append(str(R/f))
    if 'LiveTail' in t and 'struct LiveTail' not in t:
        try: d=ns['declared']('LiveTail',t)
        except TypeError: continue
        p=W/f'{i}.nl'; p.write_text(d); J.append(str(p))
def go(p):
    for m in ([],['--check'],['--contracts=assume']): (lambda r:(lambda s: s and print(p,m,sorted(set(s))))(__import__("re").findall("REACH \\w+",r.stderr)))(subprocess.run([C,*m,p],capture_output=True,text=True,errors="replace",timeout=300))
with ThreadPoolExecutor(4) as x: list(x.map(go,J))
print(len(J))
