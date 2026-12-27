"""owner.py COMPILER: the owner's nine-line original (owner/fanout3_level5.nl, unchanged) and, on lines of their own, what differs from it by one thing.
The original writes 243 equal bytes from position 0; `bad` tells that the buffer was too short. The C of every accepted safe program is run
for buffers that are empty, too short, exact and longer, against the model below, under ASan and UBSan."""
import sys,re,subprocess,tempfile,pathlib,time,os
O=(pathlib.Path(__file__).resolve().parent/'owner/fanout3_level5.nl').read_text()
def r(t,a,b,n=1): assert t.count(a)==n,(a,t.count(a)); return t.replace(a,b)
unknown=lambda t:r(r(t,'v: u8) -> bool {','a: usize, v: u8) -> bool {'),'pos: usize(0)','pos: a')
def deeper(t,n):
    names=['record']+[f'more{i}' for i in range(n)]; f=''.join(f'fn {b}(d: span<write,u8>, q: ref<write,Out>, v: u8) -> unit {{ {a}(d, q, v); {a}(d, q, v); {a}(d, q, v) }}\n' for a,b in zip(names,names[1:]))
    return r(r(t,'export(c)',f+'export(c)'),'|q| record(',f'|q| {names[-1]}(')
W={'one past the end':lambda t:r(t,'p < len(d)','p <= len(d)'),'no test':lambda t:r(t,'if (p < len(d)) { store(element(d, p), v); store(q@pos, p + usize(1)) } else { store(q@bad, true) }','store(element(d, p), v); store(q@pos, p / usize(2))'),
 'the next byte':lambda t:r(t,'element(d, p)','element(d, p + usize(1))'),
 'a shorter part in the middle':lambda t:r(t,'four(d, q, v); four(d, q, v); four(d, q, v)','four(d, q, v); if (len(d) == usize(0)) { return unit; } else { unit }; let e = subspan(d, usize(0), len(d) - usize(1)); let p = read(q@pos); if (p < len(d)) { store(element(e, p), v); } else { unit }; four(e, q, v)'),
 'used after the calls':lambda t:r(t,'let Out { pos, bad } = o; bad','let Out { pos, bad } = o; store(element(d, pos), v); bad')}
P={'THE ORIGINAL':(O,0,5),'start unknown':(unknown(O),1,5)}
for n in(1,2,35): P[f'{5+n} levels, start 0']=(deeper(O,n),0,5+n); P[f'{5+n} levels, start unknown']=(deeper(unknown(O),n),1,5+n)
P['start 7']=(r(O,'pos: usize(0)','pos: usize(7)'),0,5,7)
after=lambda t:r(t,'let Out { pos, bad } = o; bad','let Out { pos, bad } = o; if (pos < len(d)) { store(element(d, pos), read(element(d, pos))); } else { unit }; bad')
P['used after the calls with a test, start 0']=(after(O),0,5); P['used after the calls with a test, start unknown']=(after(unknown(O)),1,5)
P['a value per call']=(r(O,'put(d, q, v); put(d, q, v); put(d, q, v)','put(d, q, u8(1)); put(d, q, u8(2)); put(d, q, v)'),0,5,0,True)
for k,f in W.items(): P[f'UNSAFE {k}, start 0']=(f(O),); P[f'UNSAFE {k}, start unknown']=(f(unknown(O)),)
DRV='''#include "p.h"
#include <stdio.h>
#include <stdlib.h>
int main(int c,char**v){ size_t n=strtoull(v[1],0,10),a=strtoull(v[2],0,10); (void)a; uint8_t*b=calloc(n?n:1,1); int r=%s; printf("%%d ",r); for(size_t i=0;i<n;i++)printf("%%02x",b[i]); puts("."); free(b); return 0; }'''
bad=0
for k,p in P.items():
    d=pathlib.Path(tempfile.mkdtemp()); (d/'x.nl').write_text(p[0]); t=time.time(); f=open(d/'e','wb'); q=subprocess.Popen([sys.argv[1],'--check',str(d/'x.nl')],stdout=f,stderr=f); _,st,ru=os.wait4(q.pid,0); q.returncode=os.waitstatus_to_exitcode(st); m=re.search(r'\[([A-Z0-9-]+)\]',(d/'e').read_text()); say='accepted' if not q.returncode else m[1] if m else f'stopped {q.returncode}'
    val=''; safe=len(p)>1
    if safe and say=='accepted':
        e=subprocess.run([sys.argv[1],'--emit-c-library',str(d/'p'),str(d/'x.nl')],capture_output=True)
        if e.returncode: val='NO C'
        elif p[2]>8: val='C, not run'
        else:
            (d/'d.c').write_text(DRV%('go(b,n,a,9)' if p[1] else 'go(b,n,9)')); c=subprocess.run(['cc','-std=gnu17','-Wall','-Werror','-Wno-unused-function','-O1','-fsanitize=address,undefined','-fno-sanitize-recover=all','-I',str(d),str(d/'d.c'),str(d/'p.c'),'-o',str(d/'x')],capture_output=True,text=True)
            w=3**p[2]; n=ok=0
            for L in(0,1,5,w-1,w,w+1,w+20):
                for a in((0,1,5,L,L+3,2**64-1) if p[1] else (p[3] if len(p)>3 else 0,)):
                    b=bytearray(L); x=a; short=False
                    for i in range(w):
                        if x<L: b[x]=(1,2,9)[i%3] if len(p)>4 else 9; x+=1
                        else: short=True
                    g=subprocess.run([str(d/'x'),str(L),str(a)],capture_output=True,text=True); n+=1; ok+=not g.returncode and g.stdout.strip()==f'{int(short)} {b.hex()}.'
            val=f'{ok}/{n} runs right' if not c.returncode else 'cc '+c.stderr[:200]
    wrong=(say!='accepted')==safe or 'NO' in val or val.startswith('cc') or ('/' in val and len(set(val.split()[0].split('/')))>1); bad+=wrong
    print(f'| {k} | {say} | {ru.ru_utime+ru.ru_stime:.2f} s, {ru.ru_maxrss//1024} MB | {val} | {"no" if wrong else "yes"} |')
print('not as wanted:',bad)
