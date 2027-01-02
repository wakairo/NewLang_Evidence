# the candidate with one note taken out at a time, and main with the same one taken out
import re,subprocess,os,shutil,collections,sys
from concurrent.futures import ThreadPoolExecutor
D='-DNL_REUSE_ANSWERS=1 -DNL_SUMMARY_ENTRIES=ENTRIES_NEEDED -DNL_SUMMARY_RETURN=RETURN_NEEDED'.split()
F=[l.strip() for l in open('/tmp/t92.abs') if l.strip()]
sys.path.insert(0,'/home/user/w/d18/ev/cycle36_links'); import again
T=[again.make(i) for i in range(1000)]
V={'main':'/tmp/v36/mainsrc','fa':'/home/user/w/wt_au'}; W='/tmp/v36/um'
def sites(r):
    S=[]
    for f in('semantic_check.c','told_call_internal.h','function_summary_internal.h'):
        t=open(r+'/src/'+f).read()
        for m in re.finditer(r'\b(note_effect|effect_note_path)\(',t):
            if 'static' in t[t.rfind('\n',0,m.start()):m.start()]: continue
            S.append((f,m.start(),t[:m.start()].count('\n')+1))
    return S
def objs(v):
    d=f'{W}/o{v}'; shutil.rmtree(d,ignore_errors=True); os.makedirs(d)
    return [(V[v],c,f'{d}/{c}.o') for c in os.listdir(V[v]+'/src') if c.endswith('.c') and c!='semantic_check.c']
def cc(a): return subprocess.run(['gcc-14','-O1','-w','-std=c17','-D_GNU_SOURCE',*D,'-I'+a[0]+'/src','-I'+a[0]+'/include','-c',f'{a[0]}/src/{a[1]}','-o',a[2]],check=True)
def build(x):
    v,i,s=x; d=f'{W}/{v}{i}'; shutil.rmtree(d,ignore_errors=True); shutil.copytree(V[v]+'/src',d)
    if s:
        t=open(d+'/'+s[0]).read(); open(d+'/'+s[0],'w').write(t[:s[1]]+'X'+t[s[1]:])
        h=open(d+'/semantic_check.c').read(); open(d+'/semantic_check.c','w').write('#define Xnote_effect(...) ((void)0)\n#define Xeffect_note_path(...) ((void)0)\n'+h)
    subprocess.run(['gcc-14','-O1','-w','-std=c17','-D_GNU_SOURCE',*D,'-I'+d,'-I'+V[v]+'/include','-c',d+'/semantic_check.c','-o',d+'/sc.o'],check=True)
    subprocess.run(['gcc-14','-o',f'{W}/x{v}{i}',d+'/sc.o',*[f'{W}/o{v}/{o}' for o in os.listdir(f'{W}/o{v}')],'-lm'],check=True); shutil.rmtree(d)
def run(b,j): return subprocess.run([b,'--check',j if j[0]=='/' else '/dev/stdin'],input=None if j[0]=='/' else j,capture_output=True,text=True,errors='replace').returncode
if __name__=='__main__':
    shutil.rmtree(W,ignore_errors=True); os.makedirs(W)
    S={v:[None]+sites(V[v]) for v in V}; assert len(S['main'])==len(S['fa'])
    with ThreadPoolExecutor(4) as e:
        list(e.map(cc,[a for v in V for a in objs(v)])); list(e.map(build,[(v,i,s) for v in V for i,s in enumerate(S[v])]))
        J=F[::4]+T; B=list(e.map(lambda j:run(W+'/xmain0',j),J))
        for i,s in enumerate(S['main']):
            r={v:list(e.map(lambda j:run(f'{W}/x{v}{i}',j),J)) for v in V}
            print(s and s[0]+':'+str(s[2]),{v:('newly accepted',sum(a==0!=b for a,b in zip(r[v],B)),'lost',sum(a!=0==b for a,b in zip(r[v],B))) for v in V},flush=True)
