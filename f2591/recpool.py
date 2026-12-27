# 公開の集合を recwrap.py の形に替え、使い回す版としない版、元の形を比べる。場所は中に書いてある
import sys,os,subprocess,collections
sys.path.insert(0,'/home/user/NewLang_Evidence/f2591'); import recwrap as W
from concurrent.futures import ProcessPoolExecutor
ON,OFF='/tmp/q1-b/newlangc','/tmp/q1-o/newlangc'; D='/tmp/w/wp'; os.makedirs(D,exist_ok=True)
fs=[d+'/'+f for d in('/tmp/trk','/tmp/pool') for f in sorted(os.listdir(d))]
def one(a):
    i,f=a
    try: t=open(f).read(); w,k=W.wrap(t)
    except Exception: return f,'読めない'
    if not k: return f,'関数が無い'
    p=f'{D}/{i}.nl'; open(p,'w').write(w); r=[]
    for n in(ON,OFF):
        try: q=subprocess.run([n,p],capture_output=True,timeout=60)
        except subprocess.TimeoutExpired: os.remove(p); return f,'60秒超'
        r.append((q.returncode,q.stderr,q.stdout))
    raw=subprocess.run([ON,'--check',f],capture_output=True); s='同じ' if r[0]==r[1] else 'Cだけ違う' if r[0][:2]==r[1][:2] else '使い回しで違う'
    v='受理' if r[0][0]==0 else '断る'; u='受理' if raw.returncode==0 else '断る'
    run=''
    if r[0][0]==0 and b'int main' in r[0][2]:
        open(p+'.c','wb').write(r[0][2]); x=subprocess.run(['gcc-14','-w','-O1','-fsanitize=address,undefined','-fno-sanitize-recover=all','-DNEWLANG_RECURSION_STACK=4000000',p+'.c','-o',p+'.x'],capture_output=True)
        if x.returncode==0:
            try: y=subprocess.run([p+'.x'],capture_output=True,timeout=10); run=' 動く' if y.returncode==0 else f' 終了{y.returncode} {y.stderr[:60]}'
            except subprocess.TimeoutExpired: run=' 終わらない'
            os.remove(p+'.x')
        else: run=' gcc '+x.stderr.decode()[:80]
        os.remove(p+'.c')
    if not(u=='断る' and v=='受理' or '違う' in s or '終了' in run or 'gcc' in run): os.remove(p)
    return f'{i} {f}',f'元 {u} 替え {v} {s}{run}'
c=collections.Counter(); show=collections.defaultdict(list)
if __name__=='__main__':
    n,m=int(sys.argv[1]),int(sys.argv[2])
    with ProcessPoolExecutor(4) as p:
        for f,s in p.map(one,list(enumerate(fs))[n::m],chunksize=16): c[s]+=1; show[s].append(f)
    for s,x in c.most_common(): print(x,s,show[s][:3] if x<200 else '')
