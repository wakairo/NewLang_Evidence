import sys,re,subprocess,collections; sys.argv=['x','/tmp/v36/mn']; exec(open('/tmp/v36/w72.py').read().split("for n,w in W.items()")[0])
print(collections.Counter(re.sub(r'\d','#',' '.join(re.findall(r'u8\(usize\(\d\) - v\d\)|usize\(\d\) - v\d',T[f]))[:80]) for f in S))
def ifs(t): return re.sub(r'u8\((usize\(\d\)) - (v\d)\)',r'if (\2 <= \1) { u8(\1 - \2) } else { u8(0) }',t)
NB='/tmp/v36/nb'
for nm,g in (('as it is',lambda t:t),('if',ifs),('assert',lambda t:re.sub(r'u8\((usize\(\d\)) - (v\d)\)',r'assert(\2 <= \1); u8(\1 - \2)',t))):
    R=list(ThreadPoolExecutor(4).map(lambda f:subprocess.run([NB,'--check','/dev/stdin'],input=g(T[f]),capture_output=True,text=True),S))
    b=[r.stderr.split('\n')[0][:160] for r in R if r.returncode]; print('bodies hidden,',nm,len(S)-len(b),b[:2])
import tempfile,os
d=tempfile.mkdtemp()
f=S[1]; t=T[f]; print(f)
for nm,x in (('as it is',t),('if',ifs(t)),('assert',re.sub(r'u8\((usize\(\d\)) - (v\d)\)',r'assert(\2 <= \1); u8(\1 - \2)',t))):
    open(d+'/x.nl','w').write(x); r=subprocess.run(['/tmp/v36/mn','--emit-c17-to',d+'/x.c',d+'/x.nl'],capture_output=True,text=True); assert not r.returncode,r.stderr
    for o in('-O2',):
        subprocess.run(['gcc-14','-std=c17',o,'-c',d+'/x.c','-o',d+'/x.o'],check=True); a=subprocess.run(['objdump','-d',d+'/x.o'],capture_output=True,text=True).stdout
        print(nm,o,'lines of C',len(open(d+'/x.c').read().split('\n')),{m[0]:len(m[1].strip().split('\n')) for m in re.findall(r'<([^>\n]+)>:\n((?: .*\n)+)',a+'\n')})
