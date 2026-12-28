"""same.py OLD NEW C OUT.tsv [TEXT]: for a change that must change nothing. Every program of the fixed set (C is the folder of cycle20-summary/corpus.py) is
written as C by both compilers; exit code, every byte of the diagnostics and every byte of the C (without the version mark) are compared.
What does not give C is checked with --check as well. OUT.tsv: group, name, same or DIFF: and what differs (exit, text, C), exit, seconds and MB of both. With TEXT, only the programs that contain it. Exit 1 if anything differs."""
import sys,os,re,time,subprocess,pathlib,tempfile,collections
from concurrent.futures import ThreadPoolExecutor
OLD,NEW,C,OUT=sys.argv[1:5]; GREP=sys.argv[5].encode() if len(sys.argv)>5 else b''; C=pathlib.Path(C).resolve()
def go(cmd,d):
    with open(d+'/.err','wb+') as e:
        t=time.time(); p=subprocess.Popen(cmd,cwd=d,stdout=e,stderr=e); _,s,ru=os.wait4(p.pid,0); p.returncode=0; e.seek(0)
        return os.waitstatus_to_exitcode(s),e.read(),time.time()-t,ru.ru_maxrss/1024
def one(comp,path,lib,ext):
    with tempfile.TemporaryDirectory() as d:
        open(d+'/e.h','w').close(); x=go([comp,'--emit-c-library','lib',*(['--c-header','e.h'] if ext else []),path] if lib or ext else [comp,'--emit-c17-to','out.c',path],d); out=[(p.name,re.sub(rb'sources sha256:\w+',b'',p.read_bytes())) for p in sorted(pathlib.Path(d).glob('*')) if p.name!='.err']
        k=go([comp,'--check',path],d)[:2] if x[0] else None
        return (x[0],x[1],out,k),x[2],x[3]
def both(l):
    p=str(C/l[0]/(l[1]+'.nl')); s=open(p,'rb').read(); v=b'export(c)' in s,b'extern(c)' in s; a,b=one(OLD,p,*v),one(NEW,p,*v); return l[0],l[1],'same' if a[0]==b[0] else 'DIFF:'+'+'.join(w for w,x,y in zip(('exit','text','C','check'),a[0],b[0]) if x!=y),a[0][0],a[0][3][0] if a[0][3] else 0,a[1],b[1],a[2],b[2]
L=[l.split('\t') for l in open(C/'LIST.tsv').read().splitlines()]
L=[l for l in L if GREP in (C/l[0]/(l[1]+'.nl')).read_bytes()]
with ThreadPoolExecutor(4) as x: R=list(x.map(both,L))
open(OUT,'w').write(''.join('\t'.join(f'{v:.2f}' if isinstance(v,float) else str(v) for v in r)+'\n' for r in R))
G=collections.OrderedDict()
for r in R: G.setdefault(r[0],[]).append(r)
G['all']=R; print('| group | programs | C written | refused by the check | differ | seconds | largest MB |\n|'+' --- |'*7)
for g,I in G.items(): print(f'| {g} | {len(I)} | {sum(r[3]==0 for r in I)} | {sum(r[4]!=0 for r in I)} | {sum(r[2]!="same" for r in I)} | {sum(r[5] for r in I):.0f}, {sum(r[6] for r in I):.0f} | {max(r[7] for r in I):.0f}, {max(r[8] for r in I):.0f} |')
D=[r for r in R if r[2]!='same']; print([(r[0],r[1],r[2]) for r in D[:20]]); print(collections.Counter(r[2] for r in D)); sys.exit(bool(D))
