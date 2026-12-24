"""Run old and new C of one input with the same observation after each binding.
usage: obs.py OLD_COMPILER NEW_COMPILER FILE...; compares GCC/Clang O0/O2 output"""
import re,subprocess,sys,tempfile,pathlib
from concurrent.futures import ThreadPoolExecutor
PRE='''
#include <stdio.h>
static const void *reg[64]; static int regs[64], regn;
static int who(const void *p){for(int i=0;i<regn;++i)if(reg[i]==p)return regs[i];return p?-2:-1;}
static void onode(int s,const NODE*n);static void oopt(int s,OPT o){printf("%d:%s",s,ISSOME(o)?"Some":"None");if(ISSOME(o))printf("(%d)",who((const void*)PTR(o)));puts("");}
static void onode(int s,const NODE*n){int f=0;for(int i=0;i<regn;++i)if(reg[i]==n){f=1;}if(!f){reg[regn]=n;regs[regn++]=s;}printf("%d:payload=%d,",s,n->f1);oopt(s,n->f0);}
static void oset(int s,const void*p){printf("%d:->%d\\n",s,who(p));}
static void fin(void){puts("final");for(int i=0;i<regn;++i)onode(regs[i],reg[i]);}
'''
def old(c):
    i=c.index('int main(void) {')
    pre='#define NODE nl_node\n#define OPT nl_node_option\n#define ISSOME(o) ((o).tag==1)\n#define PTR(o) (o).ptr\n'+PRE+'#define OBS(s,x) _Generic(&(x),nl_node*:onode(s,(const void*)&(x)),const nl_node_option*:oopt(s,*(const OPT*)(const void*)&(x)),nl_node_option*:oopt(s,*(const OPT*)(const void*)&(x)),const nl_node*const*:oset(s,*(void*const*)(const void*)&(x)))\n'
    b=re.sub(r'^NL_NODE_BIND\((\d+), (\d+), \d, &(\w+)\);',r'OBS(\2,\3);',c[i:],flags=re.M)
    b=b.replace('NL_NODE_ARM(1, nl_','puts("arm1");NL_NODE_ARM(1, nl_').replace('NL_NODE_ARM(2, nl_b_2','puts("arm2");OBS(NN,nl_b_2').replace('NL_NODE_FINISH();','fin();')
    b=re.sub(r'OBS\(NN,(nl_b_2_(\d+))\)',r'OBS(\2,\1)',b)
    return c[:i]+pre+b
def new(c):
    node=re.search(r'typedef struct \{ (nl_type_\d+) f0; uint8_t f1; \} (nl_type_\d+);',c); opt,nod=node.groups()
    i=c.index('static void nl_fn_',c.index('static void nl_fn_')+5)
    pre=f'#define NODE {nod}\n#define OPT {opt}\n#define ISSOME(o) ((o).tag==2)\n#define PTR(o) (o).some\n'+PRE+'#define SKIP(x) ((void)0)\n#define OBS(s,x) _Generic(&(x),NODE*:onode(s,(const void*)&(x)),const NODE*:onode(s,(const void*)&(x)),const OPT*:oopt(s,*(const OPT*)(const void*)&(x)),OPT*:oopt(s,*(const OPT*)(const void*)&(x)),const uintptr_t*:oset(s,(void*)*(const uintptr_t*)(const void*)&(x)),default:SKIP(x))\n'
    seen=set(); out=[]
    for l in c[i:].split('\n'):
        out.append(l)
        m=re.match(r'\s*(?:const )?(?:nl_type_\d+|uintptr_t) (nl_local_(\d+)) = ',l)
        if m: out.append(f'OBS({m[2]},{m[1]});')
        a=re.match(r'    case (\d): \{',l)
        if a: out.append(f'puts("arm{a[1]}");')
    b='\n'.join(out); j=b.rindex('    return;'); b=b[:j]+'fin();\n'+b[j:]
    return c[:i]+pre+b
def run(args,**k):
    p=subprocess.run(args,capture_output=True,text=True,timeout=60,**k)
    if p.returncode or p.stderr: raise SystemExit((args,p.returncode,p.stderr[:3000]))
    return p.stdout
def one(f):
    lines=[]
    with tempfile.TemporaryDirectory() as d:
        d=pathlib.Path(d); r={}
        for n,b,x in (('old',sys.argv[1],old),('new',sys.argv[2],new)):
            (d/f'{n}.c').write_text(x(run([b,f])))
            for h in ('gcc-14','clang-23'):
                for o in ('-O0','-O2'):
                    e=d/f'{n}{h}{o}'; run([h,'-std=c17','-Wall','-Wextra','-Werror','-Wno-unused-function',o,str(d/f'{n}.c'),'-o',str(e)]); r[n,h,o]=run([str(e)])
        assert len(set(r.values()))==1,(f,{k:v for k,v in r.items()})
        return f, r['new','gcc-14','-O0']
if __name__=='__main__':
    with ThreadPoolExecutor(3) as ex:
        for f,o in ex.map(one,sys.argv[3:]): print('OK',f,'8 runs equal:',' '.join(o.split('\n')))
