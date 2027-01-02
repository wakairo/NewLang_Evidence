# the candidate with one note taken out at a time, and main with the same one taken out
import re,subprocess,os,shutil,collections,sys
from concurrent.futures import ThreadPoolExecutor
D='-DNL_REUSE_ANSWERS=1 -DNL_SUMMARY_ENTRIES=ENTRIES_NEEDED -DNL_SUMMARY_RETURN=RETURN_NEEDED'.split()
F=[l.strip() for l in open('/tmp/t92.abs') if l.strip()]
sys.path.insert(0,'/home/user/w/d18/ev/cycle36_links'); import again
T=[again.make(i) for i in range(600)]
sys.path.insert(0,'/tmp/t36e/archive/cycle36-sets'); _a=sys.argv; sys.argv=['x']; import ownfn,twotag; sys.argv=_a
def prog(x): return next(y for y in (x if isinstance(x,(tuple,list)) else (x,)) if isinstance(y,str) and 'fn ' in y)
T+=[prog(x) for x in list(ownfn.programs())[::3]]+[prog(x) for x in list(twotag.again())[::3]]
import gaps; T+=list(gaps.X.values())
V={'main':'/tmp/v36/o2src','fa':'/home/user/w/wt_st'}; W='/tmp/v36/um3'
def sites(r):
    S=[]
    for f in('semantic_check.c','told_call_internal.h','function_summary_internal.h'):
        t=open(r+'/src/'+f).read()
        for m in re.finditer(r'\b(note_effect|effect_note_path|note_stored)\(',t):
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
        h=open(d+'/semantic_check.c').read(); open(d+'/semantic_check.c','w').write('#define Xnote_stored(...) ((void)0)\n#define Xnote_effect(...) ((void)0)\n#define Xeffect_note_path(...) ((void)0)\n'+h)
    subprocess.run(['gcc-14','-O1','-w','-std=c17','-D_GNU_SOURCE',*D,'-I'+d,'-I'+V[v]+'/include','-c',d+'/semantic_check.c','-o',d+'/sc.o'],check=True)
    subprocess.run(['gcc-14','-o',f'{W}/x{v}{i}',d+'/sc.o',*[f'{W}/o{v}/{o}' for o in os.listdir(f'{W}/o{v}')],'-lm'],check=True); shutil.rmtree(d)
def run(b,j): return subprocess.run([b,'--check',j if j[0]=='/' else '/dev/stdin'],input=None if j[0]=='/' else j,capture_output=True,text=True,errors='replace').returncode
if __name__=='__main__':
    shutil.rmtree(W,ignore_errors=True); os.makedirs(W)
    S={v:[None]+sites(V[v]) for v in V}
    with ThreadPoolExecutor(4) as e:
        list(e.map(cc,[a for v in V for a in objs(v)])); list(e.map(build,[(v,i,s) for v in V for i,s in enumerate(S[v])]))
        J=F[::6]+T
        for v in V:
            B=list(e.map(lambda j:run(f'{W}/x{v}0',j),J)); print(v,'accepted',B.count(0),'of',len(B),flush=True)
            for i,s in enumerate(S[v]):
                if not s: continue
                r=list(e.map(lambda j:run(f'{W}/x{v}{i}',j),J)); n=[k-len(F[::6]) for k,(a,b) in enumerate(zip(r,B)) if a==0!=b]
                print('  ',s[0]+':'+str(s[2]),'newly accepted',len(n),n[:4],'lost',sum(a!=0==b for a,b in zip(r,B)),flush=True)
