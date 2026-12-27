"""Measures one compiler on every case. usage: measure.py COMPILER LABEL OUTDIR"""
import sys,os,json,re,time,subprocess,pathlib,tempfile,statistics,signal
import concurrent.futures as cf
root=pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0,str(root/'tools'))
import lines
cc,label,outdir=sys.argv[1:4]; out=pathlib.Path(outdir); out.mkdir(parents=True,exist_ok=True)
work=pathlib.Path(tempfile.mkdtemp(prefix='r17-')); LIMIT=120; REPS=5
def timed(args):
    """Runs args; gives exit code, output, seconds and peak memory in KiB."""
    with open(work/'o','w+b') as f:
        t=time.perf_counter(); p=subprocess.Popen(args,stdout=f,stderr=subprocess.STDOUT,start_new_session=True)
        late=False
        def stop(*_):
            nonlocal late; late=True; os.kill(p.pid,signal.SIGKILL)
        signal.signal(signal.SIGALRM,stop); signal.alarm(LIMIT)
        _,st,ru=os.wait4(p.pid,0); signal.alarm(0); d=time.perf_counter()-t
        p.returncode=0; f.seek(0); text=f.read().decode('utf8','replace')
    rc='timeout' if late else (os.waitstatus_to_exitcode(st))
    return rc,text,d,ru.ru_maxrss
def check(f):
    r=[timed([cc,'--check',str(f)])]
    while len(r)<REPS and r[0][0]!='timeout' and r[0][2]<20: r.append(timed([cc,'--check',str(f)]))
    return dict(rc=r[0][0],text=r[0][1][-1500:].replace(str(root)+'/',''),seconds=round(statistics.median(x[2] for x in r),4),runs=len(r),kib=max(x[3] for x in r))
def family(code):
    o=re.search('CONSUM|AVAILAB|OBLIGATION|CONFLICT|OWNER|RELEASE|DISCHARGE|SCOPE',code)
    v=re.search('BOUND|ARITH|DIVISOR|CONVERSION|LENGTH|RANGE|SUBSPAN|PRECISION|NUMERIC',code)
    return ('owner' if o else '')+('value' if v else '')
def judge(name,c,where,exp):
    if c['rc']==0: return 'false-accept',''
    m=re.search(r':(\d+):\d+-(\d+):\d+: error\((\w+)\)\[([\w-]+)\]',c['text'])
    if c['rc']=='timeout' or not m or c['rc']!=3 or m.group(3) in('unsupported','host'): return 'no-evidence',(m.group(4) if m else str(c['rc']))
    a,b,kind,code=int(m.group(1)),int(m.group(2)),m.group(3),m.group(4)
    # a diagnostic that spans several lines is placed by its first line
    if a in where[name] and exp[name]['family'] in family(code): return 'identified-'+kind,code
    return 'elsewhere',code
BUILDS={'gcc-san':['gcc-14','-O1','-g','-fsanitize=address,undefined','-fno-sanitize-recover=all'],
 'gcc-O3':['gcc-14','-O3'],'clang-san':['clang','-O1','-g','-fsanitize=address,undefined','-fno-sanitize-recover=all'],'clang-O3':['clang','-O3']}
def build_run(name,cfile,build,want):
    exe=work/(name+'.'+build)
    p=subprocess.run(BUILDS[build]+['-std=c17','-w','-Wl,--wrap=malloc,--wrap=calloc,--wrap=free','-o',str(exe),str(cfile),str(root/'tools/count.c')],capture_output=True,text=True)
    if p.returncode: return dict(build=build,result='compile-failed',text=p.stderr[-800:])
    try: r=subprocess.run([str(exe)],capture_output=True,text=True,timeout=60)
    except subprocess.TimeoutExpired: return dict(build=build,result='run-timeout')
    m=re.search(r'allocs=(\d+) frees=(\d+)',r.stderr); n=tuple(map(int,m.groups())) if m else None
    ok=r.returncode==0 and (want is None or n==(want,want))
    return dict(build=build,result='ok' if ok else 'wrong',rc=r.returncode,allocs=n and n[0],frees=n and n[1],text='' if ok else r.stderr[-800:])
good=json.loads((root/'expect/good.json').read_text()); bad=json.loads((root/'expect/bad.json').read_text()); where=lines.lines(root)
rows=[]
for g in ('short','merge','other','large','bad','bad_empty_main'):
    for f in sorted((root/'cases'/g).glob('*.nl')):
        c=check(f); r=dict(group=g,name=f.stem,check=c)
        if g.startswith('bad'): r['judgement'],r['code']=judge(f.stem,c,where,bad)
        if c['rc']==0:
            cf_=work/(g+'-'+f.stem+'.c'); rc,t,d,k=timed([cc,'--emit-c17-to',str(cf_),str(f)])
            r['emit']=dict(rc=rc,seconds=round(d,4),kib=k,text='' if rc==0 else t[-800:])
        rows.append(r)
jobs=[(r,b) for r in rows if r.get('emit',{}).get('rc')==0 for b in BUILDS]
with cf.ThreadPoolExecutor(os.cpu_count()) as ex:
    fut=[(r,ex.submit(build_run,r['group']+'-'+r['name'],work/(r['group']+'-'+r['name']+'.c'),b,None if r['group'].startswith('bad') else good[r['name']]['allocs'])) for r,b in jobs]
    for r,x in fut: r.setdefault('runs',[]).append(x.result())
(out/(label+'.json')).write_text(json.dumps(rows,indent=1,ensure_ascii=False))
def pick(v,q): v=sorted(v); return v[min(len(v)-1,max(0,-(-len(v)*q//100)-1))]
def row(title,rs):
    if not rs: return '| %s | 0 | | | | |'%title
    s=[r['check']['seconds'] for r in rs]; k=[r['check']['kib'] for r in rs]
    return '| %s | %d | %.3f | %.3f | %.3f | %.1f |'%(title,len(rs),statistics.median(s),pick(s,95),max(s),max(k)/1024)
L=['# '+label,'','## 正しい例','','| 組 | 本数 | CHECK 受理 | C の生成に失敗 | C のコンパイルに失敗 | 4つの形で全部正しく動いた |','| --- | --- | --- | --- | --- | --- |']
for g in ('large','short','merge','other'):
    a=[r for r in rows if r['group']==g]; y=[r for r in a if r['check']['rc']==0]
    L.append('| %s | %d | %d | %d | %d | %d |'%(g,len(a),len(y),sum(r['emit']['rc']!=0 for r in y),sum(any(x['result']=='compile-failed' for x in r.get('runs',[])) for r in y),sum(len(r.get('runs',[]))==4 and all(x['result']=='ok' for x in r['runs']) for r in y)))
L+=['','## 悪い例','','| 組 | 誤受理 | 見分けた（semantic） | 見分けた（precision） | 別の所で停止 | 証拠なし |','| --- | --- | --- | --- | --- | --- |']
for g in ('bad','bad_empty_main'):
    a=[r['judgement'] for r in rows if r['group']==g]
    L.append('| %s | %d | %d | %d | %d | %d |'%(g,a.count('false-accept'),a.count('identified-semantic'),a.count('identified-precision'),a.count('elsewhere'),a.count('no-evidence')))
small=[r for r in rows if r['group']!='large' and not r['name'].startswith('g0')]
L+=['','## 検査の時間（秒）と最大のメモリ（MiB）','','| 組 | 本数 | 中央値 | p95 | 最長 | 最大のメモリ |','| --- | --- | --- | --- | --- | --- |',
 row('小さい物・受理',[r for r in small if r['check']['rc']==0]),row('小さい物・拒否',[r for r in small if r['check']['rc']!=0])]
for r in rows:
    if r not in small: L.append(row('%s/%s（%s）'%(r['group'],r['name'],'受理' if r['check']['rc']==0 else '拒否'),[r]))
L+=['','## 1本ごと','','| 組/名前 | CHECK | 判定 | 秒 | MiB | 診断又は実行 |','| --- | --- | --- | --- | --- | --- |']
for r in rows:
    c=r['check']; note=c['text'].strip().split('\n')[0].replace('|','\\|')[:200] if c['rc']!=0 else ('emit %s '%r['emit']['rc'] if r['emit']['rc']!=0 else '')+' '.join('%s=%s'%(x['build'],x['result']) for x in r.get('runs',[]))
    L.append('| %s/%s | %s | %s | %.3f | %.1f | %s |'%(r['group'],r['name'],c['rc'],r.get('judgement',''),c['seconds'],c['kib']/1024,note))
(out/(label+'.md')).write_text('\n'.join(L)+'\n'); print('\n'.join(L[:L.index('## 1本ごと')]))
