import subprocess,re,os,sys,time
from concurrent.futures import ThreadPoolExecutor as T
R=sys.argv[1]; TR='/tmp/w/e165edcd/tests/p2507/trace.c'
def go(b,a):
    t=time.time()
    try:p=subprocess.run([f'/tmp/w/{b}/newlangc']+a,capture_output=True,text=True,timeout=30)
    except subprocess.TimeoutExpired:return 'TO','',30
    m=re.findall(r'\[([A-Z][A-Z0-9]*(?:-[A-Z0-9]+)+)\]',p.stderr);return p.returncode,m[0] if m else '',time.time()-t
def one(a):
    d,n=a;f=f'{R}/{d}/{n}';u=f'/tmp/w/run/{d}_{n}'
    if os.path.exists(u+'.c'):os.remove(u+'.c')
    o=go('bold',['--check',f]);b=go('bnew',['--check',f]);c=go('bnew',['--emit-c17-to',u+'.c',f]);x=''
    if c[0]==0:
        q=subprocess.run(['gcc-14','-std=c17','-O1','-w','-fsanitize=address,undefined',u+'.c',TR,'-Wl,--wrap=malloc,--wrap=calloc,--wrap=free','-o',u+'.x'],capture_output=True,text=True)
        if q.returncode:x='CCFAIL '+q.stderr[:200]
        else:
            for k in '01234':
                r=subprocess.run([u+'.x'],capture_output=True,text=True,env=dict(os.environ,P2507_FAIL=k),timeout=20);t=r.stdout.split();A=sum(y[0]=='A' for y in t);F=sum(y[0]=='F' for y in t);x+='ok ' if r.returncode==0 and A==F and 'anitizer' not in r.stderr else f'BAD({r.returncode},{A},{F}) '
    return f'{d:4} {n[:-3]:34} {o[0]}/{o[1]} -> {b[0]}/{b[1]} c17={c[0]}/{c[1]} {b[2]:.2f}s {x}'
J=[(d,n) for n in sorted(os.listdir(R+'/own')) for d in('heap','own')]
print('\n'.join(T(4).map(one,J)))
