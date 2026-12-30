import subprocess,glob,re,os,sys
R=sys.argv[1]
def go(s,a):
    p=subprocess.run([f'/tmp/w/{s}/b/newlangc']+a,capture_output=True,text=True,timeout=20); m=re.findall(r'\[([A-Z][A-Z0-9]*(?:-[A-Z0-9]+)+)\]',p.stderr); return (p.returncode,m[0] if m else '')
for n in sorted(os.listdir(R+'/own')):
    row=[n[:-3]]
    for d in('heap','own'):
        f=f'{R}/{d}/{n}'
        a=go('c7881021',['--check',f]);b=go('0a4864c9',['--check',f]);c=go('0a4864c9',['--emit-c17-to','/tmp/w/x.c',f]); x=''
        if c[0]==0:
            q=subprocess.run(['gcc-14','-std=c17','-O1','-w','-fsanitize=address,undefined','/tmp/w/x.c','/tmp/w/0a4864c9/tests/p2507/trace.c','-Wl,--wrap=malloc,--wrap=calloc,--wrap=free','-o','/tmp/w/x.x'],capture_output=True,text=True)
            if q.returncode: x='CCFAIL'
            else:
                for k in '01234':
                    r=subprocess.run(['/tmp/w/x.x'],capture_output=True,text=True,env=dict(os.environ,P2507_FAIL=k),timeout=10);t=r.stdout.split()
                    A=sum(y[0]=='A' for y in t);F=sum(y[0]=='F' for y in t); x+=('ok' if r.returncode==0 and A==F and 'anitizer' not in r.stderr else f'BAD({r.returncode},{A},{F})')+' '
        row.append(f"{d}: {a[0]}{a[1]and'/'+a[1]} -> {b[0]}{b[1]and'/'+b[1]} c17={c[0]}{c[1]and'/'+c[1]} {x}")
    print(' | '.join(row))
