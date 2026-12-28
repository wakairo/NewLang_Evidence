"""goal.py OLD NEW SETS: the practical goals of cycle 21 (#2615): the check of L1, B35, L01 and B16 within 10 s, and writing C within 1,024 MB. One at a time, three times, the middle one."""
import sys,os,time,subprocess,tempfile,statistics
F=[('L1','good/r20/L1'),('L01','good/r19/L01'),('B35','bad/r20/B35'),('B16','bad/r18/B16'),('N32','bad/r19/N32'),('L02 of round 18','good/r18/L02'),('L2 of round 20','good/r20/L2'),('waiting A','limits/waiting/A_as_is')]
def run(c,a,f):
    R=[]
    for _ in range(3):
        with tempfile.TemporaryDirectory() as d:
            t=time.time(); p=subprocess.Popen([os.path.abspath(c),*a,f],cwd=d,stdout=-3,stderr=-3); _,s,u=os.wait4(p.pid,0); p.returncode=0; R.append((time.time()-t,u.ru_maxrss/1024,os.waitstatus_to_exitcode(s)))
    return '%.1f s, %.0f MB%s'%(statistics.median(r[0] for r in R),max(r[1] for r in R),'' if R[0][2]==0 else ' (exit %d)'%R[0][2])
print('| program | check, OLD | check, NEW | C, OLD | C, NEW |\n|'+' --- |'*5)
for n,f in F:
    f=os.path.abspath(f'{sys.argv[3]}/{f}.nl'); s=open(f).read(); a=['--emit-c-library','l'] if 'export(c)' in s else ['--emit-c17-to','o.c']
    print('|',n,'|',' | '.join(run(c,x,f) for x in(['--check'],a) for c in sys.argv[1:3]),'|',flush=True)
