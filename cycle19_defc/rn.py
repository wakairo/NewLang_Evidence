import subprocess,sys,os,resource,time
# rn.py ENV.. -- cmd: time and peak memory
i=sys.argv.index('--'); e=dict(os.environ,**dict(x.split('=',1) for x in sys.argv[1:i])); t=time.time()
p=subprocess.Popen(sys.argv[i+1:],env=e); _,st,ru=os.wait4(p.pid,0); print('rc',st>>8,'%.1fs %dMB'%(time.time()-t,ru.ru_maxrss/1024),file=sys.stderr)
