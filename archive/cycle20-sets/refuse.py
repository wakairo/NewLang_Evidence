"""refuse.py BASE CANDIDATE C LONG NOTBOTH: time to refuse, for the programs that both refuse, by group; CPU seconds, base and candidate back to back.
C: corpus.py of cycle20-summary; LONG: long.py --write DIR; NOTBOTH: notboth.py ... --keep DIR."""
import sys,os,subprocess,pathlib,resource,time,collections,tempfile; from concurrent.futures import ThreadPoolExecutor
B,N,C,LG,NB=sys.argv[1:6]; C=pathlib.Path(C)
def cpu(b,p):
    q=subprocess.Popen([b,'--check',str(p)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); _,st,ru=os.wait4(q.pid,0); q.returncode=os.waitstatus_to_exitcode(st); return q.returncode,ru.ru_utime+ru.ru_stime
G={g:sorted((C/g).glob('*.nl')) for g in('r18-good','r18-bad','r19-good','r19-bad','lost')}; G['public']=sorted((C/'public').glob('*.nl'))[::9]; G['mix']=sorted((C/'mix').glob('*.nl'))[::6]; G['triples']=sorted((C/'triples').glob('*.nl'))[::12]
G['long bad']=sorted(pathlib.Path(LG).glob('*[a-z].nl')); G['long bad']=[p for p in G['long bad'] if 'good' not in p.name]; G['notboth bad']=[p for p in sorted(pathlib.Path(NB).glob('*.nl')) if 'good' not in p.name][::4]
one=lambda p:(p,cpu(B,p),cpu(N,p))
for g,P in G.items():
    with ThreadPoolExecutor(3) as x: R=[r for r in x.map(one,P) if r[1][0]==3==r[2][0]]
    if not R: continue
    k=sorted(r[2][1]/max(r[1][1],.002) for r in R); w=sorted(R,key=lambda r:r[1][1]-r[2][1])[:3]
    print(f'{g:12} refused by both {len(R):5}  s {sum(r[1][1] for r in R):7.1f} {sum(r[2][1] for r in R):7.1f}  = {sum(r[2][1] for r in R)/sum(r[1][1] for r in R):.2f}  middle {k[len(k)//2]:.2f}  over 2x and 0.5 s: {sum(r[2][1]>max(.5,2*r[1][1]) for r in R)}  worst',[(r[0].name,round(r[1][1],2),round(r[2][1],2)) for r in w],flush=True)
