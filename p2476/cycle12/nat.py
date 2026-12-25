"""Run the right programs of eight rounds that only the prototype accepts, failing each allocation once."""
import sys;sys.argv=['x'];sys.path.insert(0,'/tmp/w')
import table,hap2,os,subprocess
src=open('/tmp/pr/tests/p2507/trace.c').read().replace('LIVE = 16','LIVE = 64');open('/tmp/w/t7.c','w').write(src)
subprocess.run(['gcc-14','-c','-fno-builtin','/tmp/w/t7.c','-o','/tmp/w/t7.o'],check=True)
for name,v in table.T.items():
    if v[0]!='ok':continue
    t=table.text(name,8 if '残る' not in name and '違う' not in name else 4)
    if '他の資源' not in name and '配列' not in name:t='\n'.join(l for l in t.split('\n') if not(l.startswith('fn ') and 'HeapArray' in l))  # main's C17 defect
    open('n.nl','w').write(t);p=subprocess.run(['/tmp/w/nl3.sh','n.nl'],capture_output=True,text=True)
    if p.returncode:print('refused',name);continue
    open('n.c','w').write(p.stdout);subprocess.run(['gcc-14','-std=c17','-w','-O2','-fsanitize=address,undefined','-fno-sanitize-recover=all','-fno-builtin','n.c','t7.o','-Wl,--wrap=malloc,--wrap=calloc,--wrap=free','-o','n'],check=True)
    bad=runs=0
    for f in range(0,60):
        q=subprocess.run(['./n'],capture_output=True,text=True,env=dict(os.environ,P2507_FAIL=str(f)));e=q.stdout.split();runs+=1
        a=sorted(x[1:].split(':')[0] for x in e if x[0]=='A');b=sorted(x[1:] for x in e if x[0]=='F');bad+=bool(q.returncode or q.stderr or a!=b)
        if bad==1 and (q.returncode or q.stderr or a!=b):print(f,q.returncode,q.stderr[:200],q.stdout[-200:])
    print(name,runs,'bad',bad,'allocations',max(int(subprocess.run(['./n'],capture_output=True,text=True,env=dict(os.environ,P2507_FAIL=str(z))).stdout.count('A')) for z in (0,59)),flush=True)
