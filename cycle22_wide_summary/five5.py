import os,sys,time,subprocess,shutil
b=sys.argv[1]
for p in ['L1','L01','B35','B16','N32']:
  f=f'/tmp/orig/{p}.nl'; m='fn main(' in open(f).read()
  for a in (['--check'],['--emit-c17-to','/tmp/zz.c'] if m else ['--emit-c-library','/tmp/zzl']):
    if p=='N32' and a[0]!='--check': continue
    shutil.rmtree('/tmp/zzl',ignore_errors=True)
    if os.path.isfile('/tmp/zzl'): os.remove('/tmp/zzl')
    t=time.time(); q=subprocess.Popen([b,*a,f],stdout=-3,stderr=-3); _,s,r=os.wait4(q.pid,0)
    print(p,a[0],os.waitstatus_to_exitcode(s),'%.1fs %dMB'%(time.time()-t,r.ru_maxrss//1024),flush=True)
