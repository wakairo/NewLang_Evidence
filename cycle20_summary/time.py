"""User time of --check with two compilers, and of --audit-summaries, over a list of programs."""
import sys,subprocess,resource
F=[l.strip() for l in open(sys.argv[1])]
def t(cmd):
    a=resource.getrusage(resource.RUSAGE_CHILDREN)
    for f in F: subprocess.run([*cmd,f],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    b=resource.getrusage(resource.RUSAGE_CHILDREN); return b.ru_utime+b.ru_stime-a.ru_utime-a.ru_stime
D='/home/user/w/d18/'
for r in range(int(sys.argv[2])):
    print([round(x,1) for x in (t([D+'c19/newlangc','--check']),t([D+'s96/newlangc','--check']),t([D+'s96/newlangc','--audit-summaries']))],flush=True)
