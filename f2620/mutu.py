"""統合版（PR 2620）に、段Aと段Cの欠陥53個（f2596/mutc.py の表）を1つずつ入れる。入口も要約が先（NEWLANG_SUMMARY_ENTRIES=always）。
python3 mutu.py worktree 作業場所 [番号…]。出す物：誤受理になった数（Fの道具で）と、リポジトリの試験のどれが気付いたか"""
import sys,subprocess,shutil,os,re,threading,queue
S,W=sys.argv[1:3]; H=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); A6=H+'/f2596/'; T=S+'/tests/p2596/'
src=open(A6+'mutc.py').read().split("only=[int(x)")[0]; os.environ['SRC']=S; ns={}; exec(src,ns); M=list(ns['M']); FIX=ns['FIX']
try: from extra import X as EX, FIX2; M+=EX; FIX.update(FIX2)
except ImportError: pass
FILES=sorted({m[1] for m in M}|{'src/main.c','src/c17_export_internal.h','src/c17_copy_call_internal.h','src/integer_guard.c'})
def run(k,*a):
    try: q=subprocess.run(['python3','-B',*a],capture_output=True,text=True,cwd=A6,timeout=int(os.environ.get('WAIT','250'))); return q.returncode,q.stdout+q.stderr[-400:]
    except subprocess.TimeoutExpired: return 99,'時間切れ'
def num(p,s): m=re.findall(p,s); return int(m[-1]) if m else -1
def test(k):
    if os.environ.get('SHOW'):
        z=run(k,'effects.py',k)[1]+run(k,'toldfuzz.py',k,'2500','500000')[1] ; print(z[:int(os.environ['SHOW'])]); return {},{}
    if os.environ.get('BIG'):    # 大きい乱数だけ
        z=run(k,os.path.dirname(os.path.abspath(__file__))+'/bigrun.py',k,os.environ['BIG'],'50000')[1]; return {w:num(r'(\d+) \S* ?\S*'+w,z) for w in ('誤受理','答えが違う')},{}
    if os.environ.get('EDGE'):   # 狙った例だけ
        z=run(k,os.path.dirname(os.path.abspath(__file__))+'/edge.py',k)[1]; return {'狙った例 '+'、'.join(re.findall('誤受理 (.*[^0-9].*)',z)):num(r'誤受理 (\d+)',z)},{}
    bad={'335組':num(r'誤受理 (\d+)',run(k,'effects.py',k)[1]),'手書き':num(r'誤受理 (\d+)',run(k,'toldhand.py',k)[1])}
    z=run(k,'toldfuzz.py',k,'2500','500000')[1]; bad['乱数']=max(0,num(r"!!! 誤受理': (\d+)",z)); bad['重なり']=num(r'漏れ (\d+)',run(k,'meet.py',k)[1]); bad['隠れた効果']=num(r'漏れ (\d+)',run(k,'hidden.py',k)[1])
    bad['狙った例']=num(r'誤受理 (\d+)',run(k,os.path.dirname(os.path.abspath(__file__))+'/edge.py',k)[1])
    see={}
    for n,a in (('told',(T+'told.py',k)),('audit',(T+'audit.py',k)),('entries',(T+'entries.py',k,'gcc-14')),('audit_inputs',(T+'audit_inputs.py',k,'10000'))):
        if n!='audit_inputs' or not any(see.values()): see[n]=run(k,*a)[0]!=0   # 重いので、ほかが気付いた時は流さない
    return bad,see
def tree(j):
    d=f'{W}/t{j}'
    if not os.path.isdir(d):
        subprocess.run(['cp','-r',S,d]); subprocess.run(['rm','-rf',d+'/.git'])
        subprocess.run(['cmake','-S',d,'-B',d+'/b','-G','Ninja','-DCMAKE_BUILD_TYPE=Release','-DCMAKE_C_COMPILER=gcc-14','-DNEWLANG_FRONTEND_ONLY=ON','-DBUILD_TESTING=OFF','-DNEWLANG_SUMMARY_ENTRIES=always'],stdout=subprocess.DEVNULL)
    return d
def work(j,q):
    d=tree(j)
    while True:
        try: i=q.get_nowait()
        except queue.Empty: return
        n,f,a,b=M[i]; a,b=FIX.get(n,(a,b))
        for g in FILES: shutil.copyfile(S+'/'+g,d+'/'+g)
        s=open(d+'/'+f).read()
        if a and s.count(a)!=1: print(i,n,'!! 当てはまる所',s.count(a),flush=True); continue
        if a: open(d+'/'+f,'w').write(s.replace(a,b))
        p=subprocess.run(['ninja','-j1','-C',d+'/b','newlangc'],capture_output=True,text=True)
        if p.returncode: print(i,n,'組めない',re.findall('error:.*',p.stdout)[:2],flush=True); continue
        bad,see=test(d+'/b/newlangc'); t=sum(v for v in bad.values() if v>0); w=[k for k,v in see.items() if v]
        print(i,n,'| 誤受理',t,{k:v for k,v in bad.items() if v},'| 気付いた試験',w or 'なし','| !!! 足りない' if t and not w else '',flush=True)
if __name__=='__main__':
    os.makedirs(W,exist_ok=True); q=queue.Queue()
    for i in ([int(x) for x in sys.argv[3:]] or range(len(M))): q.put(i)
    L=[threading.Thread(target=work,args=(j,q)) for j in range(int(os.environ.get('JOBS','4')))]; [t.start() for t in L]; [t.join() for t in L]
