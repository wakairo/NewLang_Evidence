import os,json,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import lib,good_h,good_c,good_w,bad
O=sys.argv[1]; man={'good':[],'bad':[],'header':[]}
def w(p,s):
    p=os.path.join(O,p); os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'w').write(s)
EMPTY='fn main() -> unit { unit }\n'
def main_of(src,m): return src+m
for i,t,v,d,h,c in lib.GOOD:
    for k,s in v.items(): w(f'good/{i}/{k}.nl',s)
    w(f'good/{i}/driver.c','#include "harness.h"\n#include "unit.h"\n'+('#include "ext.h"\n' if h else '')+'int main(void) {\n'+d.strip('\n')+'\nreturn h_done(); }\n')
    if h: w(f'good/{i}/ext.h','#ifndef EXT_H\n#define EXT_H\n'+h+'#endif\n'); w(f'good/{i}/ext.c','#include "ext.h"\n'+c)
    man['good'].append(dict(id=i,title=t,variants=list(v),ext=bool(h)))
for i,t,v in lib.BAD:
    e={}
    for k,(s,m) in v.items():
        prim=[];alt=[];out=[]
        for n,l in enumerate(s.splitlines(),1):
            if l.endswith(' @@'): prim.append(n); l=l[:-3]
            elif l.endswith(' @~'): alt.append(n); l=l[:-3]
            out.append(l)
        assert len(prim)==1 and '@@' not in '\n'.join(out) and '@~' not in '\n'.join(out),(i,k,prim)
        s='\n'.join(out)+'\n'
        w(f'bad/{i}/{k}.nl',s+m); w(f'bad/{i}/{k}.empty.nl',s+EMPTY)
        e[k]=dict(line=prim[0],also=alt,op=out[prim[0]-1].strip())
    man['bad'].append(dict(id=i,title=t,variants=e))
for i,t,v in lib.HDR:
    e={}
    for k,(s,h) in v.items():
        w(f'header/{i}/{k}.nl',s)
        if h: w(f'header/{i}/{k}.h','#include <stdbool.h>\n#include <stddef.h>\n#include <stdint.h>\n'+h+'\n')
        e[k]=dict(header=bool(h),decl=h)
    man['header'].append(dict(id=i,title=t,variants=e))
w('manifest.json',json.dumps(man,ensure_ascii=False,indent=1)+'\n')
for a,b in man.items(): print(a,len(b),'groups',sum(len(x['variants']) for x in b),'files')
