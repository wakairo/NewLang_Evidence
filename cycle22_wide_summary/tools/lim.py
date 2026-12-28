import sys,os,subprocess,concurrent.futures as cf,time
lst,out,b=sys.argv[1:]; files=[l.strip() for l in open(lst)]
def one(f):
    t=time.time(); L=f'/tmp/cwt/lim{os.environ["TW"]}.{hash(f)&0xffffffffffff:x}'
    with open(L,'wb') as e:
        p=subprocess.Popen([b,'--check',f],stdout=subprocess.DEVNULL,stderr=e); _,st,ru=os.wait4(p.pid,0); p.returncode=0
    s=[l for l in open(L,errors='replace') if l.startswith('ST ') ]; os.unlink(L)
    return '\t'.join(map(str,[os.waitstatus_to_exitcode(st),f'{ru.ru_utime+ru.ru_stime:.3f}',sum('telling=1 search=0 passes=1' in l for l in s),sum('search=1 passes=1' in l for l in s),sum('telling=0 search=0' in l for l in s),sum('search=1' in l for l in s),f]))
with cf.ThreadPoolExecutor(4) as ex, open(out,'w') as o:
    for l in ex.map(one,files): o.write(l+'\n')
