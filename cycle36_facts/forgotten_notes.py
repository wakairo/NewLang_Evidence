import re,subprocess,os,shutil,collections,sys
from concurrent.futures import ThreadPoolExecutor
R='/home/user/w/wt_au/src'; D='-DNL_REUSE_ANSWERS=1 -DNL_SUMMARY_ENTRIES=ENTRIES_NEEDED -DNL_SUMMARY_RETURN=RETURN_NEEDED'.split()
F=[l.strip() for l in open('/tmp/t92.abs') if l.strip()]
sys.path.insert(0,'/home/user/w/d18/ev/cycle36_links'); sys.path.insert(0,'/tmp/v36'); import again
T=[again.make(i) for i in range(400)]
S=[('base',None,None)]
for f in('semantic_check.c','told_call_internal.h','function_summary_internal.h'):
    t=open(R+'/'+f).read()
    for m in re.finditer(r'(?<!void )\b(note_effect|effect_note_path)\(',t):
        if 'static' in t[t.rfind('\n',0,m.start()):m.start()] : continue
        S.append((f'{f}:{t[:m.start()].count(chr(10))+1}',f,m.start()))
def build(x):
    n,f,at=x; i=S.index(x); d=f'/tmp/v36/um/{i}'; shutil.rmtree(d,ignore_errors=True); shutil.copytree(R,d)
    if f:
        t=open(d+'/'+f).read(); open(d+'/'+f,'w').write(t[:at]+'(void)'+t[at:] if False else t[:at]+'X'+t[at:])
        h=open(d+'/semantic_check.c').read(); open(d+'/semantic_check.c','w').write('#define Xnote_effect(...) ((void)0)\n#define Xeffect_note_path(...) ((void)0)\n'+h)
    q=subprocess.run(['gcc-14','-O1','-w','-std=c17','-D_GNU_SOURCE',*D,'-I'+d,'-I'+R+'/../include','-c',d+'/semantic_check.c','-o',d+'/sc.o'],capture_output=True,text=True)
    if q.returncode: return n,q.stderr[:200]
    O=[f'/tmp/v36/ax/{c}' for c in os.listdir('/tmp/v36/ax') if c!='semantic_check.c.o']
    subprocess.run(['gcc-14','-o',f'/tmp/v36/um/x{i}',d+'/sc.o',*O,'-lm'],check=True); shutil.rmtree(d); return n,None
def run(i,j):
    q=subprocess.run([f'/tmp/v36/um/x{i}','--check',j if j[0]=='/' else '/dev/stdin'],input=None if j[0]=='/' else j,capture_output=True,text=True,errors='replace')
    return q.returncode,'XUNLOGGED' in q.stderr
os.makedirs('/tmp/v36/um',exist_ok=True)
with ThreadPoolExecutor(4) as e:
    for n,b in e.map(build,S):
        if b: print('!!',n,b)
    J=F[::3]+T; B=None
    for i,x in enumerate(S):
        if not os.path.exists(f'/tmp/v36/um/x{i}'): continue
        r=list(e.map(lambda j:run(i,j),J)); B=B or r
        print(x[0],'caught in',sum(a[1] for a in r),'programs; answer changed in',sum(a[0]!=b[0] for a,b in zip(r,B)),'newly accepted',sum(a[0]==0!=b[0] for a,b in zip(r,B)),'and not caught',sum(a[0]!=b[0] and not a[1] for a,b in zip(r,B)),flush=True)
