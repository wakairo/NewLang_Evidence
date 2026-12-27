"""Run the C of two compilers with records: each number and link that a name
receives, each struct local when its scope ends, and each heap block before it
is freed. Names carry the symbol number, which both emitters print."""
import collections,json,os,re,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
A,B,CLANG=sys.argv[1:4]
NUM={'uint8_t','size_t','bool','_Bool','uint16_t','uint32_t','uint64_t','unsigned','int'}
BASE='''#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <stddef.h>
void rec_num(const char*,unsigned long);void rec_link(const char*,int,uintptr_t);void rec_struct(const char*,const void*);
extern void (*rec_block)(void*,size_t);
'''
W='''#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
void*__real_malloc(size_t);void __real_free(void*);
static int n;static struct{void*p;size_t z;}L[64];static struct{const void*p;char s[32];}S[256];static int ns;
void (*rec_block)(void*,size_t);
static int fail(void){char*e=getenv("K");return e?atoi(e):0;}
void*__wrap_malloc(size_t z){n++;if(n==fail()){printf("N%d:%zu\\n",n,z);return 0;}void*p=__real_malloc(z);memset(p,0xA5,z);if(n<64){L[n].p=p;L[n].z=z;}printf("A%d:%zu\\n",n,z);return p;}
void __wrap_free(void*p){for(int i=1;i<64;i++)if(p&&L[i].p==p){printf("F%d\\n",i);if(rec_block)rec_block(p,L[i].z);L[i].p=0;memset(p,0x5A,L[i].z);__real_free(p);return;}printf("BADFREE\\n");}
void rec_num(const char*s,unsigned long v){printf("%s=%lu\\n",s,v);}
void rec_struct(const char*s,const void*p){if(ns<256){S[ns].p=p;strcpy(S[ns++].s,s);}}
void rec_link(const char*s,int some,uintptr_t p){if(some==2){printf("%s=unset\\n",s);return;}if(!some){printf("%s=none\\n",s);return;}
 for(int i=1;i<64;i++)if(L[i].p&&(uintptr_t)L[i].p==p){printf("%s=block %d\\n",s,i);return;}
 for(int i=ns-1;i>=0;i--)if((uintptr_t)S[i].p==p){printf("%s=local %s\\n",s,S[i].s);return;}
 printf("%s=elsewhere\\n",s);}
__attribute__((destructor))static void z(void){for(int i=0;i<64;i++)if(L[i].p)printf("LEAK%d\\n",i);}
'''
def types(c):
    T={};link={}
    for m in re.finditer(r'typedef struct \{ uint8_t tag; union \{ uintptr_t some; \}; \} (\w+);',c): link[m[1]]=('.tag==2','.some','.tag==1')
    if 'nl_node_option' in c: link['nl_node_option']=('.tag==1','.ptr','.tag==0')
    for m in re.finditer(r'^(?:typedef )?struct (\w* ?)\{(.*?)\}\s*(\w*);',c,re.M):
        name=m[3] or m[1].strip();F=[]
        for d in m[2].split(';'):
            d=d.strip()
            if not d:continue
            q=re.match(r'(?:const )?(\w+) (f\d+(?:\s*,\s*f\d+)*)$',d)
            if not q:F=None;break
            F+=[(x.strip(),q[1]) for x in q[2].split(',')]
        if F and all(t in NUM or t in link or t in T for _,t in F):T[name]=F
    return T,link
def show(T,link,label,expr,t):
    if t in link:return f'rec_link("{label}",{expr}{link[t][0]}?1:{expr}{link[t][2]}?0:2,(uintptr_t){expr}{link[t][1]});'
    if t in T:return ''.join(show(T,link,f'{label}.{f}',f'{expr}.{f}',u) for f,u in T[t])
    return f'rec_num("{label}",(unsigned long){expr});'
def instrument(c):
    # The five-block emitter writes without spaces.
    c=re.sub(r'\bnl_option\b','nl_node_option',c);c=re.sub(r'\}(nl_\w+;)',r'} \1',c)
    c=re.sub(r'(typedef struct|struct nl_node)\{',r'\1 {',c);c=re.sub(r'(\bnl_b_\d+_\d+)=(?!=)',r'\1 = ',c)
    T,link=types(c);out=[];kinds={};stack=[[]];seen=0;first=None;pend=[]
    known=set(T)|set(link)|NUM
    heads=[]
    for l in c.split('\n'):
        s=l.strip()
        body=len(stack)>1
        if s.startswith('}') and body:
            dump=stack.pop();
            text=''.join(show(T,link,'end '+k,v,t) for k,v,t in sorted(dump))
            if text:
                i=len(out)
                while i and re.match(r'\s*(break;|return\b.*;|NL_NODE_FINISH.*|NL_HEAP_FINISH.*)$',out[i-1]):i-=1
                out.insert(i,text)
        for t,name in re.findall(r'\b(\w+) (?:const )?(nl_local_\d+|nl_b_\d+_\d+)(?= = |,|\))',s): kinds[name]=t
        out.append(l)
        net=(s.endswith('{')and not s.startswith('typedef'))or (s.startswith('{ ')and s.count('{')>s.count('}'))
        if net:stack.append([])
        q=re.match(r'\(void\)(nl_local_(\d+));$',s)
        if q and body and kinds.get(q[1]) in known and not re.match(r'(?:const )?\w+ (?:const )?'+q[1]+r'\b',out[-2].strip()) and f'"s{q[2]}' not in out[-2]:
            out.append(show(T,link,'s'+q[2],q[1],kinds[q[1]]));seen+=1
        m=re.match(r'(?:const )?(\w+) (?:const )?(nl_b_\d+_(\d+)) = .*;$',s) or re.match(r'(?:const )?(\w+) (?:const )?(nl_local_(\d+)) = .*;$',s)
        if m and body and m[1] in known and '*' not in s.split('=')[0]:
            k='s'+m[3]
            if m[1] in T:
                out.append(f'rec_struct("{k}",&{m[2]});');stack[-1].append((k,m[2],m[1]))
            out.append(show(T,link,k,m[2],m[1]));seen+=1
    code='\n'.join(out)
    blk=[t for t in T]
    fn='static void my_block(void*p,size_t z){\n'+''.join(f'if(z==sizeof({t})){{{t} v=*({t}*)p;{show(T,link,"heap","v",t)}}}\n' for t in blk)+'if(z==1)rec_num("heap",*(unsigned char*)p);}\n__attribute__((constructor))static void my_init(void){rec_block=my_block;}\n'
    i=code.index('int main(void)')
    j=min([x for x in (code.find('\nstatic void nl_fn_'),i-1) if x>0])
    return BASE+code[:i]+fn+code[i:],seen
CC=[('gcc-14 -O0 UBSan',['gcc-14','-O0','-fsanitize=undefined']),('gcc-14 -O3',['gcc-14','-O3']),
    ('clang -O0 UBSan',[CLANG,'-O0','-fsanitize=undefined','-fno-sanitize-recover=all']),('clang -O3',[CLANG,'-O3'])]
def sub(a,b):
    it=iter(b);return all(x in it for x in a)
def run(C,f,n,rec,cc):
    c=subprocess.run([C,f],capture_output=True,text=True).stdout
    seen=0
    if rec:c,seen=instrument(c)
    open(n+'.c','w').write(c)
    g=subprocess.run([*cc,'-std=c17','-w','-fno-builtin','-g0',n+'.c','/tmp/nc/w.o','-Wl,--wrap=malloc,--wrap=free','-o',n],capture_output=True,text=True)
    if g.returncode:raise Exception(f+' '+g.stderr[:600])
    R=[]
    for k in range(20):
        q=subprocess.run([n],capture_output=True,text=True,env={'K':str(k)},timeout=20)
        if k and f'N{k}:' not in q.stdout:break
        R.append((q.returncode,q.stdout.split('\n'),q.stderr[:200]))
    return R,seen
def val(x):return [re.sub(r'^(end )?s\d+','v',re.sub(r'local s\d+','local',e)) for e in x]
def ev(x):return [e for e in x if re.match(r'(A|N|F|LEAK|BADFREE)',e) or e.startswith('heap')]
def one(x):
    i,f=x;o=[]
    for j,(name,cc) in enumerate(CC):
        for rec in(0,1):
            try:a,sa=run(A,f,f'/tmp/nc/{i}a',rec,cc);b,sb=run(B,f,f'/tmp/nc/{i}b',rec,cc)
            except Exception as e:o.append((f,name,rec,'ERR '+str(e)));continue
            ok=len(a)==len(b)and all(p[0]==q[0]==0 and p[2]==q[2]=='' and ev(p[1])==ev(q[1]) for p,q in zip(a,b))
            full='-'
            if rec:
                full='equal' if all(p[1]==q[1] for p,q in zip(a,b)) else 'old within new' if all(sub(p[1],q[1]) for p,q in zip(a,b)) else 'old within new, other order' if all(not(collections.Counter(p[1])-collections.Counter(q[1])) for p,q in zip(a,b)) else 'values as before, other names' if all(sub(val(p[1]),val(q[1])) for p,q in zip(a,b)) else 'DIFFERENT'
            o.append((f,name,rec,'same' if ok else 'DIFF',full,len(a),sum(len(p[1])-1 for p in a),sum(len(p[1])-1 for p in b),a,b))
    return o
if __name__=='__main__':
    open('/tmp/nc/w.c','w').write(W);subprocess.run(['gcc-14','-w','-fno-builtin','-c','/tmp/nc/w.c','-o','/tmp/nc/w.o'],check=True)
    F=[l.split('\t')[0] for l in open(sys.argv[4])][1:]
    with ThreadPoolExecutor(4) as e:X=[y for x in e.map(one,enumerate(F)) for y in x]
    json.dump(X,open('/tmp/contents.json','w'))
    K=collections.Counter((x[1],'records' if x[2] else 'plain',x[3] if x[3][:3]!='ERR' else 'ERR',x[4] if len(x)>4 else '') for x in X)
    for k,v in sorted(K.items()):print(v,k)
    print('runs',sum(x[5] for x in X if len(x)>4),'records old/new, one compiler',sum(x[6] for x in X if len(x)>4 and x[2] and x[1]=='clang -O3'),sum(x[7] for x in X if len(x)>4 and x[2] and x[1]=='clang -O3'))
    for x in X:
        if x[3][:3]=='ERR':print(x[3][:500]);break
    bad=[x for x in X if len(x)>4 and x[1]=='gcc-14 -O3' and x[2] and x[4] not in('equal','old within new')]
    for x in bad[:3]:print(x[0],x[4],[(sorted((collections.Counter(p[1])-collections.Counter(q[1])).items()),sorted((collections.Counter(q[1])-collections.Counter(p[1])).items())) for p,q in zip(x[8],x[9])][:1])
