# 統合した版（#2543）の2つの読み方で、判定が割れる例を数える。
#   python3 readings.py main 候補 最初の読み方だけの版 普通の経路だけの版 組 [開始 終了]     KEEP= に、main が断り候補が受理する物を残す
# 出力の組：main／候補／最初／普通 の判定。check と、Cを出した時の両方。
import sys,os,subprocess,tempfile,re,collections
from concurrent.futures import ThreadPoolExecutor
import same
K=sys.argv[1:5]; s=sys.argv[5]; a,b=(int(x) for x in (sys.argv[6:8] or (0,0))); keep=os.environ.get('KEEP')
def mk(p): m=re.search(r'\[([A-Z0-9-]+)\]',p.stderr); return 'OK' if not p.returncode else f'{p.returncode}:'+(m[1] if m else 'CRASH' if p.returncode<0 else '?')
def one(q):
    i,t=q; r=[]
    with tempfile.TemporaryDirectory() as d:
        open(d+'/i.nl','w').write(t)
        for k in K:
            c=mk(subprocess.run([k,'--check','i.nl'],cwd=d,capture_output=True,text=True,timeout=400)); e=''
            if 'extern(c' not in t: e=mk(subprocess.run([k,*(['--emit-c-library','u'] if 'export(c)' in t else ['--emit-c17-to','o.c']),'i.nl'],cwd=d,capture_output=True,text=True,timeout=400)); [os.remove(d+'/'+f) for f in os.listdir(d) if f!='i.nl']
            r.append((c,e))
    return i,t,r
def items():
    if s in('toc','exits','limitsrc2'): m=__import__(s if s!='limitsrc2' else 'limitrun2'); return list(m.S.items())
    if s=='readloops': import loops13; return list(loops13.S.items()) if hasattr(loops13,'S') else []
    return same.items(s,a,b)
c=collections.Counter(); g=lambda x:x if x=='OK' else 'x'
with ThreadPoolExecutor(4) as ex:
    for i,t,(m,n,f,o) in ex.map(one,items()):
        c['main/候補/最初/普通 '+'/'.join(g(x[0]) for x in(m,n,f,o))]+=1
        if m[0]!='OK' and n[0]=='OK':
            c['新しく受理']+=1
            if keep: os.makedirs(keep,exist_ok=True); open(f'{keep}/{s}-{str(i).replace("/","_")}.nl','w').write(t)
        if m[0]=='OK' and n[0]!='OK': print('!!! 後退',i,m,n)
        if n[0]=='OK' and n[1] not in('OK',''): c['受理してCにならない '+n[1]]+=1; c['  うちmainでもならない']+=m[0]=='OK' and m[1]!='OK'; m[1]=='OK' and print('!!! Cにならなくなった',i,m,n)
        if n[1]=='OK' and n[0]!='OK': print('!!! checkは断りCは出る',i,n)
        if f[0]=='OK' and o[0].startswith('3:') : c['最初は受理、普通は断る '+o[0]]+=1
        if f[0]!='OK' and o[0]=='OK': c['最初は断る、普通は受理 '+f[0]]+=1
        if any('CRASH' in y for x in(n,f,o) for y in x): print('!!! CRASH',i,n,f,o)
print('==',s,a,b); [print('  ',k,v) for k,v in sorted(c.items(),key=lambda x:-x[1])]
