import subprocess,re,glob,sys,collections,time
k=int(sys.argv[1]);t0=time.time()
F=sorted(glob.glob('/tmp/w/in/*.nl'))+sorted(glob.glob('/tmp/w/0a4864c9/tests/**/*.nl',recursive=True))+sorted(glob.glob('/tmp/w/0a4864c9/tests/**/*.pank',recursive=True))
def r(s,f):
    try:
        p=subprocess.run([f'/tmp/w/{s}/b/newlangc','--check',f],capture_output=True,text=True,errors='replace',timeout=6)
        m=re.findall(r'\[([A-Z][A-Z0-9]*(?:-[A-Z0-9]+)+)\]',p.stderr); return p.returncode,m[0] if m else ''
    except subprocess.TimeoutExpired: return 'TO',''
with open(f'/tmp/w/reg{k}.tsv','w') as o:
    for f in F[k::4]:
        a=r('c7881021',f);b=r('0a4864c9',f); o.write(f'{f}\t{a[0]}\t{a[1]}\t{b[0]}\t{b[1]}\n'); o.flush()
print(k,len(F[k::4]),'done',round(time.time()-t0))
