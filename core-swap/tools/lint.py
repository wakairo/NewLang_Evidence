import json,subprocess,re,os,shlex,concurrent.futures as cf
W='/home/user/w/'
def cc(b,f):
    for e in json.load(open(W+b+'/compile_commands.json')):
        if e['file'].endswith(f):
            a=shlex.split(e['command']); out=[]; skip=0
            for x in a[1:]:
                if skip: skip=0; continue
                if x in('-o','-MF','-MQ','-MT'): skip=1; continue
                if x in('-c','-MD','-MP','-MMD') or x.endswith(f) or x.startswith('-O'): continue
                out.append(x)
            return e['directory'],out
cu=(W+'dl/cu',['-std=gnu23','-I.','-Ilib','-Isrc'])
gd=(W+'gitp',None)
C={'31':cc('ul31-b','misc-utils/namei.c'),'61':cc('ul61-b','term-utils/script-playutils.c'),'69':cc('ul69-b','lib/match.c'),'87':cc('ul87-b','text-utils/hexdump-parse.c'),
 '53':cc('glib-b','glib/gvarianttypeinfo.c'),'109':cc('glib-b','glib/gtimezone.c'),'133':cc('glib-b','glib/gutf8.c'),
 '71':cu,'75':cu,'187':cu,'307':cu}
m=subprocess.run("make -C gitp -n CC=gcc-14 NO_CURL=1 NO_EXPAT=1 NO_TCLTK=1 NO_GETTEXT=1 -W builtin/config.c builtin/config.o | grep -E 'gcc-14 .*builtin/config.o'",shell=True,cwd=W,capture_output=True,text=True).stdout
a=[x for x in shlex.split(m.split('&&')[-1])]
g=[x for x in a if x.startswith(('-I','-D','-std'))]
srcdir={'35':'builtin/config.c','195':'promisor-remote.c','245':'revision.c'}
for k in srcdir: C[k]=(W+'gitp',g)
orig={'31':'misc-utils','61':'term-utils','69':'lib','87':'text-utils','53':'glib','109':'glib','133':'glib'}
def run(k,v,name,extra,comp='gcc-14'):
    d,fl=C[k]; inc=[]
    t={'31':'ul31','61':'ul61','69':'ul69','87':'ul87'}.get(k)
    if t: inc=[f'-I{W}{t}/{orig[k]}']
    if k in('53','109','133'): inc=[f'-I{W}glib/glib',f'-I{W}glib-b/glib']
    if k in srcdir: inc=[f'-I{W}gitp',f'-I{W}gitp/builtin']
    r=subprocess.run([comp,*fl,*inc,*extra,'-c',f'{W}swap/{k}/{v}.c','-o','/dev/null'],cwd=d,capture_output=True,text=True)
    if r.returncode: return {('BUILD',r.stderr[:300])}
    return {(re.search(r'\[-W[^\]]*\]',l) or [''])[0]+' '+re.sub(r'^\S+?:(\d+):\d+: warning: ','',l) for l in r.stderr.splitlines() if 'warning:' in l}
jobs={}
with cf.ThreadPoolExecutor(3) as ex:
    for k in C:
        for v in('bad','fixed'):
            jobs[k,v,'Wall']=ex.submit(run,k,v,'Wall',['-O2','-Wall','-Wextra'])
            for o in('-O0','-O2'): jobs[k,v,'fanalyzer'+o]=ex.submit(run,k,v,'an',[o,'-fanalyzer'])
for k in sorted(C,key=int):
    for t in('Wall','fanalyzer-O0','fanalyzer-O2'):
        b,f=jobs[k,'bad',t].result(),jobs[k,'fixed',t].result()
        print(k,t,len(b),len(f),'only bad:',sorted(map(str,b-f))[:4])
