import subprocess,sys,os,glob,tempfile,re,time,collections
from concurrent.futures import ThreadPoolExecutor
B={'old':'/tmp/w/b_old/newlangc','new':'/tmp/w/b_new/newlangc'}
def front(n,f,o):
    t=time.time()
    try: r=subprocess.run([n,'--check',f],capture_output=True,text=True,timeout=40)
    except subprocess.TimeoutExpired: return 'TIMEOUT',40
    dt=time.time()-t
    if r.returncode:
        m=re.search(r'\[([A-Z0-9-]+)\]',r.stderr+r.stdout); return 'CHECK '+(m.group(1) if m else (r.stderr+r.stdout)[:80]),dt
    r=subprocess.run([n,'--emit-c17-to',o,f],capture_output=True,text=True)
    return ('EMIT' if r.returncode==0 else 'C17 '+(r.stderr+r.stdout)[:100].replace('\n',' ')),dt
def one(f):
    with tempfile.TemporaryDirectory() as d:
        a,ta=front(B['old'],f,d+'/a.c');b,tb=front(B['new'],f,d+'/b.c'); n=''
        if b=='EMIT':
            if a=='EMIT' and open(d+'/a.c').read()==open(d+'/b.c').read(): n='same'
            else:
                n='gcc'
                if subprocess.run(['gcc-14','-std=c17','-w','-O1','-fsanitize=address,undefined','-fno-sanitize-recover',d+'/b.c','-o',d+'/x']).returncode==0:
                    try:n='run'+str(subprocess.run([d+'/x'],capture_output=True,timeout=20).returncode)
                    except subprocess.TimeoutExpired:n='runTO'
        return f,a,b,n,ta,tb
fs=sorted(glob.glob(sys.argv[1]+'/**/*.nl',recursive=True))
with ThreadPoolExecutor(4) as e:R=list(e.map(one,fs))
print(len(R),'old',sum(r[1]=='EMIT' for r in R),'new',sum(r[2]=='EMIT' for r in R),'time',sum(r[4] for r in R),sum(r[5] for r in R))
print('native',collections.Counter(r[3] for r in R))
print('lost',[r for r in R if r[1]=='EMIT' and r[2]!='EMIT'])
bad=[r for r in R if '_BAD' in r[0]]
print('BAD',len(bad),[r for r in bad if r[2]=='EMIT'])
for r in R:
    if r[1]!=r[2]: print(r[0].split('advisor-probes/')[-1],r[1],'->',r[2],r[3])
