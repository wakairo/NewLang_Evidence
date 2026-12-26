# 守りを外した版の検出力。危険な例の束を1度だけ作り、全部の版に流す（危険かどうかは解釈器 interp.py が決める）
#   python3 mutdeck.py make 束.pkl 開始 終了 [SEC=秒]     python3 mutdeck.py run 束.pkl newlangc…
import sys,os,time,pickle,io,contextlib,collections,subprocess
D=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[D,os.path.join(D,'../f2516')]
from concurrent.futures import ThreadPoolExecutor,ProcessPoolExecutor
def work(a):
    lo,hi,step,sec=a; T=time.time()+sec; import loops; from interp import verdict
    A,sys.argv=sys.argv,['x','0','0']; os.environ['SEC']='0'; g={'__name__':'__main__','__file__':os.path.join(D,'loopmut13.py')}
    with contextlib.redirect_stdout(io.StringIO()): exec(open(g['__file__']).read(),g)
    out=[]; n=0
    for s in range(lo,hi,step):
        if time.time()>T: break
        t=g['gen'](s); n+=1
        try: v=verdict(t,loops.IN)[0]
        except Exception: continue
        if v is not None: out.append((f'seed{s}',t))
    return n,out
if __name__=='__main__':
    if sys.argv[1]=='make':
        a,b=int(sys.argv[3]),int(sys.argv[4]); sec=float(os.environ.get('SEC','45'))
        with ProcessPoolExecutor(4) as x: R=list(x.map(work,[(a+i,b,4,sec) for i in range(4)]))
        import loops; from loops13 import loops as L
        from interp import verdict
        F=[(n,s) for n,s in L.cases() if '/ok' not in n and verdict(s,L.IN)[0] is not None]; M=[y for _,o in R for y in o]
        pickle.dump((F,M),open(sys.argv[2],'wb')); print('fixed',len(F),'random',len(M),'of',sum(n for n,_ in R),'seeds from',a)
    else:
        import loops; F,M=pickle.load(open(sys.argv[2],'rb'))
        for k in sys.argv[3:]:
            with ThreadPoolExecutor(4) as x: r=list(x.map(lambda y:loops.chk(k,y[1])=='OK',F+M))
            h=[n for (n,_),q in zip(F+M,r) if q]; print(os.path.basename(k),'fixed',sum(r[:len(F)]),'random',sum(r[len(F):]),h[:3],flush=True)
