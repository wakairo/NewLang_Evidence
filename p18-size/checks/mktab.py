import json,os,subprocess
T='/tmp/p18/proto/tests/'
CLI='/tmp/p18/pb/newlangc'; OLD='/tmp/p18/nloff'
out={}
for d in ('p1579','p1587','p1596','p1598','p1615','p1623'):
    orc={}
    for o in ('oracle.json','supplemental.json','reconcile-oracle.json'):
        if os.path.exists(T+f'{d}/{o}'): orc.update(json.load(open(T+f'{d}/{o}')))
    for f in sorted(os.listdir(T+d+'/source')):
        n=f[:-3]; e=orc.get(n,{}); src=T+f'{d}/source/{f}'
        r=subprocess.run([CLI,'--check',src],capture_output=True,text=True)
        r0=subprocess.run([OLD,'--check',src],capture_output=True,text=True)
        assert (r.returncode,r.stderr)==(r0.returncode,r0.stderr),src
        if r.returncode:
            code=r.stderr.split('[')[1].split(']')[0]
            print(d,n,'refused',code,'|',e.get('diagnostic') or e.get('check') or e.get('diagnostic_family'))
            out[f'{d}/source/{f}']=code; continue
        calls=e.get('calls',e.get('runtime_calls')); vals=e.get('bindings',e.get('entry_bindings')); con=e.get('conditions',[])
        if 'visits' in e: calls=[[v[1],v[2]] for v in e['visits']]
        if 'trace' in e:
            calls=[[x.split()[1],*map(int,x.split()[2:])] for x in e['trace'] if x.startswith('CALL')]
            con=[int(x.split()[1]) for x in e['trace'] if x.startswith('COND')]
            vals={x.split()[1]:int(x.split()[2]) for x in e['trace'] if x.startswith('BIND')}
        src_missing = calls is None
        if src_missing: print(d,n,'NO ORACLE'); 
        out[f'{d}/source/{f}']={'calls':[' '.join(map(str,c)) for c in calls or []],'conditions':[int(c) for c in con],'values':vals or {}}
json.dump(out,open('/tmp/p18/tab.json','w'),indent=1)
