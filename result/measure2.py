#!/usr/bin/env python3
# 使い方: python3 -I measure.py NEWLANGC OUTDIR [--header 'テンプレート'] [--only 正規表現]
#   ヘッダの渡し方は候補の --help で決まる。テンプレートの {h} をヘッダのパスに置き換える（既定: --c-header {h}）
import sys,os,re,json,subprocess,time,statistics,argparse,concurrent.futures as cf
R='/home/user/r14/out'
ap=argparse.ArgumentParser();ap.add_argument('nl');ap.add_argument('out');ap.add_argument('--header',default='--c-header {h}');ap.add_argument('--only',default='')
A=ap.parse_args(); O=os.path.abspath(A.out); os.makedirs(O,exist_ok=True)
man=json.load(open(R+'/manifest.json')); only=re.compile(A.only)
NOTBUG=('unsupported','syntax','backend','resource','internal')
ANY=re.compile(r'BD|BH18|BH20|BC12|BC13|BC15')   # 形や位置そのものが悪い例。診断の種類を問わない
def run(c,t=120,**k):
    try: return subprocess.run(c,capture_output=True,text=True,timeout=t,errors='replace',**k)
    except subprocess.TimeoutExpired: return subprocess.CompletedProcess(c,124,'','TIMEOUT')
def check(p):
    ts=[]
    for _ in range(5):
        a=time.perf_counter(); r=run([A.nl,'--check',p]); ts.append((time.perf_counter()-a)*1000)
    return r,statistics.median(ts)
def diag(r):
    m=re.search(r':(\d+):(\d+)-(\d+):(\d+): error\((\w+)\)\[([\w-]+)\]: (.*)',r.stderr)
    return dict(l0=int(m[1]),l1=int(m[3]),kind=m[5],code=m[6],msg=m[7]) if m else dict(l0=0,l1=0,kind='?',code='?',msg=(r.stderr.strip().split('\n') or [''])[0][:200])
def judge(gid,e,r):
    if r.returncode==0: return '証拠なし',None
    d=diag(r)
    if r.returncode<0 or r.returncode==124 or d['kind']=='?': return '別の所で停止',d
    here=d['l0'] in [e['line'],*e['also']] or d['l0']<=e['line']<=d['l1']
    return ('見分けた' if here and (d['kind'] not in NOTBUG or ANY.match(gid)) else '別の所で停止'),d
CCS=[('gcc-14',),('clang',)]
WR=['-Wl,'+','.join('--wrap='+f for f in('malloc','calloc','realloc','aligned_alloc','free'))]
def emit(p,h,d,c):
    os.makedirs(d,exist_ok=True)
    return run([A.nl,'--contracts='+c,'--emit-c-library',d+'/unit',p]+(A.header.format(h=h).split() if h else []))
def good_one(g,v):
    p=f'{R}/good/{g["id"]}/{v}.nl'; r,ms=check(p); o=dict(id=g['id'],v=v,ms=ms,check=r.returncode==0)
    if r.returncode: o['diag']=diag(r); o['state']='CHECKで拒否'; return o
    o['runs']={}
    h=f'{R}/good/{g["id"]}/ext.h' if g['ext'] else None
    for c in('check','assume'):
        d=f'{O}/{g["id"]}{v}/{c}'; e=emit(p,h,d,c)
        if e.returncode: o['state']='CHECKは通りCの生成で拒否'; o['diag']=diag(e); return o
        for (cc,) in CCS:
            for name,fl in(('san',['-O1','-g','-fsanitize=address,undefined','-fno-sanitize-recover=all','-fno-omit-frame-pointer']),('O3',['-O3'])):
                x=f'{d}/{cc}-{name}'; src=[f'{d}/unit.c',*([f'{d}/unit_extern.c'] if os.path.exists(f'{d}/unit_extern.c') else []),f'{R}/good/{g["id"]}/driver.c',f'{R}/harness/harness.c']+([f'{R}/good/{g["id"]}/ext.c'] if h else [])
                k=run([cc,'-std=gnu17','-Wall','-Wextra',*fl,'-I',R+'/harness','-I',d,'-I',f'{R}/good/{g["id"]}',*src,'-o',x,*WR])
                key=f'{c}/{cc}/{name}'
                if k.returncode: o['runs'][key]='Cのコンパイルで拒否: '+(re.search(r'error:.*',k.stderr) or [k.stderr[:200]])[0]; continue
                y=run([x],60,env={**os.environ,'ASAN_OPTIONS':'detect_leaks=1'})
                bad=y.returncode!=0 or 'Sanitizer' in y.stderr or 'runtime error' in y.stderr or not y.stdout.strip().split('\n')[-1].startswith('OK')
                o['runs'][key]='OK' if not bad else ('実行で不一致: '+(y.stdout[-400:]+y.stderr[-400:]))
                w=re.search(r'unit\.[ch].*warning:.*',k.stderr)
                if w: o.setdefault('warn',w[0][:200])
    o['state']='OK' if all(x=='OK' for x in o['runs'].values()) else next(x for x in o['runs'].values() if x!='OK').split(':')[0]
    return o
def bad_one(g,v,e):
    p=f'{R}/bad/{g["id"]}/{v}'; r,ms=check(p+'.nl'); q,ms2=check(p+'.empty.nl')
    s,d=judge(g['id'],e,r); s2,d2=judge(g['id'],e,q); o=dict(id=g['id'],v=v,ms=ms,ms2=ms2,main=s,empty=s2,diag=d,diag2=d2,want=e)
    if r.returncode==0:
        k=run([A.nl,p+'.nl']); o['emit']='生成した' if k.returncode==0 else '生成で拒否: '+diag(k)['msg']
    return o
def hdr_one(g,v,e):
    p=f'{R}/header/{g["id"]}/{v}'; r,ms=check(p+'.nl'); o=dict(id=g['id'],v=v,check=r.returncode==0,ms=ms)
    if r.returncode: o['state']='CHECKで拒否'; o['diag']=diag(r); return o
    d=f'{O}/{g["id"]}{v}'; m=emit(p+'.nl',p+'.h' if e['header'] else None,d,'check')
    if m.returncode: o['state']='生成で停止'; o['diag']=diag(m); return o
    o['cc']={}
    for (cc,) in CCS:
        k=run([cc,'-std=c17','-fsyntax-only','-I',d,'-I',os.path.dirname(p),d+'/unit.c',*([d+'/unit_extern.c'] if os.path.exists(d+'/unit_extern.c') else [])])
        o['cc'][cc]=(re.search(r'error:.*',k.stderr) or ['?'])[0][:160] if k.returncode else '通った'
    o['state']='Cのコンパイルで停止' if all(x!='通った' for x in o['cc'].values()) else '証拠なし'
    return o
T0=time.time()
with cf.ThreadPoolExecutor(max(1,(os.cpu_count() or 2)-1)) as ex:
    f={k:[ex.submit(fn,g,v,*( [g['variants'][v]] if k!='good' else [])) for g in man[k] if only.search(g['id']) for v in g['variants']] for k,fn in(('good',good_one),('bad',bad_one),('header',hdr_one))}
    res={k:[x.result() for x in v] for k,v in f.items()}
json.dump(res,open(O+'/result.json','w'),ensure_ascii=False,indent=1)
from collections import Counter,defaultdict
print('所要',round(time.time()-T0),'秒')
print('正しい例',dict(Counter(x['state'] for x in res['good'])))
print('悪い例 main付き',dict(Counter(x['main'] for x in res['bad'])),' mainを空に',dict(Counter(x['empty'] for x in res['bad'])))
print('ヘッダ',dict(Counter(x['state'] for x in res['header'])))
def split(rows,key):
    d=defaultdict(set)
    for x in rows: d[x['id']].add(x[key])
    return [i for i,s in d.items() if len(s)>1],len(d)
for n,r,k in(('正しい例',res['good'],'state'),('悪い例',res['bad'],'main'),('悪い例(空)',res['bad'],'empty'),('ヘッダ',res['header'],'state')):
    a,b=split(r,k); print('割れた組',n,len(a),'/',b,a)
print('CHECKが通りCで断る',sum(x['check'] and x['state'].startswith(('CHECKは','Cの')) for x in res['good']))
acc=[x['ms'] for x in res['good'] if x['check']]+[x['ms'] for x in res['bad'] if x['main']=='証拠なし']+[x['ms'] for x in res['header'] if x['check']]
rej=[x['ms'] for x in res['good'] if not x['check']]+[x['ms'] for x in res['bad'] if x['main']!='証拠なし']+[x['ms'] for x in res['header'] if not x['check']]
for n,v in(('受理',acc),('拒否',rej)):
    if v: print(f'検査の時間 {n} n={len(v)} 中央値 {statistics.median(v):.1f}ms 最長 {max(v):.1f}ms')
