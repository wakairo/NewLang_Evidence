#!/usr/bin/env python3
"""measure.py NEWLANGC ORIGINALS OUT  : 全部の原本を検査・生成・コンパイル・実行し、OUT/results.json と診断を書く"""
import json, os, subprocess as S, sys, time, statistics as st
from concurrent.futures import ThreadPoolExecutor
nl, orig, out = map(os.path.abspath, sys.argv[1:4]); here=os.path.dirname(os.path.abspath(__file__))
os.makedirs(out, exist_ok=True); W=os.path.join(out,'work'); os.makedirs(W, exist_ok=True)
SAN='-O1 -g -fsanitize=address,undefined -fno-sanitize-recover=all -fno-omit-frame-pointer'.split()
CFG={'gcc-san':['gcc-14']+SAN,'gcc-O3':['gcc-14','-O3'],'clang-san':['clang']+SAN,'clang-O3':['clang','-O3']}
WRAP='-Wl,'+','.join('--wrap='+f for f in 'malloc calloc aligned_alloc posix_memalign realloc free'.split())
def run(c, t=60):
    try: p=S.run(c,capture_output=True,text=True,timeout=t,errors='replace'); return p.returncode,p.stdout,p.stderr
    except S.TimeoutExpired: return 'timeout','',''
def clean(s): return s.replace(orig+'/','').replace(W+'/','').replace(out+'/','')
def check(rel): r=run([nl,'--check',os.path.join(orig,rel)]); return dict(rc=r[0],diag=clean(r[1]+r[2]).strip())
good=json.load(open(orig+'/expected_good.json')); bad=json.load(open(orig+'/expected_bad.json'))
def build_run(rel, runs, tag):
    """ライブラリとmainの両方を生成し、4通りでコンパイルして実行"""
    o={}; b=os.path.join(W,tag); src=os.path.join(orig,rel)
    r=run([nl,'--emit-c-library',b,src]); o['emit_lib']=dict(rc=r[0],diag=clean(r[1]+r[2]).strip())
    r=run([nl,'--emit-c17-to',b+'_main.c',src]); o['emit_main']=dict(rc=r[0],diag=clean(r[1]+r[2]).strip())
    for c,cmd in CFG.items():
        x=o[c]={}
        if o['emit_lib']['rc']==0:
            e=f'{b}.{c}'; r=run(cmd+['-std=c17','-fno-builtin-malloc','-fno-builtin-calloc','-fno-builtin-free','-DLIB_H="%s.h"'%b,b+'.c',here+'/harness.c',WRAP,'-o',e],180)
            x['lib_cc']=dict(rc=r[0],diag=clean(r[2])[:3000])
            if r[0]==0:
                r=run([e]+[f"{q['k']}:{q['fail_nth']}" for q in runs]); got=[list(map(int,l.split())) for l in r[1].splitlines()]
                want=[[q['k'],q['fail_nth'],q['value'],q['allocs'],q['frees']] for q in runs]
                x['lib_run']=dict(rc=r[0],got=got,ok=(r[0]==0 and got==want),err=clean(r[2])[:3000]); os.remove(e)
        if o['emit_main']['rc']==0:
            e=f'{b}_main.{c}'; r=run(cmd+['-std=c17',b+'_main.c','-o',e],180); x['main_cc']=dict(rc=r[0],diag=clean(r[2])[:3000])
            if r[0]==0: r=run([e]); x['main_run']=dict(rc=r[0],err=clean(r[2])[:3000]); os.remove(e)
    o['ok']=o['emit_lib']['rc']==0 and o['emit_main']['rc']==0 and all(o[c].get('lib_run',{}).get('ok') and o[c].get('main_run',{}).get('rc')==0 for c in CFG)
    return o
def g(rel):
    r=check(rel); d=dict(check=r)
    if r['rc']==0: d.update(build_run(rel,good[rel]['runs'],rel[5:-4].replace('/','__')))
    d['verdict']='rejected' if r['rc'] else 'pass' if d['ok'] else ('split' if (d['emit_lib']['rc'] or d['emit_main']['rc'] or any(d[c].get(k,{}).get('rc') for c in CFG for k in('lib_cc','main_cc'))) else 'WRONG')
    return d
def m(n):
    d={v:check(f'{v}/{n}.pnk') for v in('bad','bad_emptymain','bad_twin')}
    for v in('bad','bad_emptymain'):
        if d[v]['rc']==0:
            b=f'{W}/{v}__{n}.c'; r=run([nl,'--emit-c17-to',b,f'{orig}/{v}/{n}.pnk']); d[v]['emit']=dict(rc=r[0],diag=clean(r[1]+r[2]).strip())
            if r[0]==0:
                r=run(CFG['gcc-san']+['-std=c17',b,'-o',b+'.x'],180); d[v]['cc']=r[0]
                if r[0]==0: r=run([b+'.x']); d[v]['run']=dict(rc=r[0],err=clean(r[2])[:1500])
    return d
with ThreadPoolExecutor(4) as ex:
    G=dict(zip(good,ex.map(g,good))); B=dict(zip(bad,ex.map(m,bad)))
# 時間: 1本ずつ直列。各9回の中央値をその1本の値とする
T={}
for rel in list(good)+[f'{v}/{n}.pnk' for n in bad for v in('bad','bad_emptymain','bad_twin')]:
    ts=[]
    for _ in range(9):
        t=time.perf_counter(); p=S.run([nl,'--check',os.path.join(orig,rel)],stdout=S.DEVNULL,stderr=S.DEVNULL); ts.append((time.perf_counter()-t)*1000)
    T[rel]=dict(ms=round(st.median(ts),3),accepted=p.returncode==0,samples=[round(x,3) for x in ts])
def summ(v):
    v=sorted(v); return dict(n=len(v),median=round(st.median(v),3),p95=v[max(0,-(-95*len(v)//100)-1)],max=v[-1]) if v else dict(n=0)
json.dump(dict(good=G,bad=B,times=T,time_summary=dict(accepted=summ([x['ms'] for x in T.values() if x['accepted']]),rejected=summ([x['ms'] for x in T.values() if not x['accepted']]))),open(out+'/results.json','w'),ensure_ascii=False,indent=1)
