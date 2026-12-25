"""Pank versions vs the same loop in C, each in its own translation unit, interleaved, pinned to one CPU.
usage: speed.py NEWLANGC NLDIR CPU REPS OUT.tsv [case...]"""
import re,subprocess,sys,tempfile,statistics as st,pathlib,random
NC,D,CPU,REPS,OUT=sys.argv[1:6]; ONLY=sys.argv[6:]; D=pathlib.Path(D)
H='#include <stdint.h>\n#include <stddef.h>\n#include <stdbool.h>\n#include <string.h>\n#include <stdlib.h>\n'
MK=lambda chk,cnt:'size_t FN(const uint8_t*s,size_t n){size_t f=0,i=0;while(i<n){if(s[i]==37){size_t k=i+1;%s if(s[k]==98){%s f++;}i=k+1;}else i++;}return f;}'%(chk,cnt)
ST=lambda pre,chk:'bool FN(uint8_t*d,size_t m,const uint8_t*s,size_t k,size_t n,size_t off){%s size_t left=n-off;for(size_t i=0,j=off;i<left;i++,j++){%s d[i]=s[j];}return true;}'%(pre,chk)
CP=lambda T,pre,chk:'void FN(%s*d,size_t m,const %s*s,size_t n){%s for(size_t i=0;i<n;i++){%s d[i]=s[i];}}'%(T,T,pre,chk)
G=lambda a,b:'uint64_t FN(const uint32_t*s,size_t k,const uint32_t*ix,size_t n){uint64_t t=0;for(size_t i=0;i<n;i++){size_t j=ix[i];%s uint64_t x=s[j];%s t+=x;}return t;}'%(a,b)
AL=lambda a:'static void*(*volatile vm)(size_t)=malloc;static void*(*volatile vc)(size_t,size_t)=calloc;static void(*volatile vf)(void*)=free;uint32_t FN(size_t n,uint32_t x){if(n>PTRDIFF_MAX/4)return 0;uint32_t*p=%s;if(!p)return 0;for(size_t i=0;i<n;i++)p[i]=x;vf(p);return x;}'%a
CASES={}
def case(name,sizes,proto,data,call,pank,c): CASES[name]=(sizes,proto,data,call,pank,c)
case('marks',(16,4096),'size_t %s(const uint8_t*,size_t)','uint8_t*a=malloc(n);for(size_t i=0;i<n;i++)a[i]=rnd()%16==0?37:(rnd()%8?97:98);if(a[n-1]==37)a[n-1]=97;','F(a,n)',
 {'普通のPank':('marks_plain','check'),'assert・確認あり':('marks_trust','check'),'assert・確認なし（数だけ）':('marks_unch','assume'),'assert・確認なし（添字も）':('marks_trust','assume')},
 {'C・終わりの確認あり':MK('if(k>=n)return f;',''),'C・確認なし':MK('','')})
case('strip',(16,4096),'_Bool %s(uint8_t*,size_t,const uint8_t*,size_t,size_t,size_t)','uint8_t*d=calloc(n,1),*a=calloc(n+3,1);','F(d,n,a,n+3,n+3,3)',
 {'普通のPank（回数ごとの確認）':('strip_plain','check'),'普通のPank（off + i）':('strip_direct','check'),'assert・確認あり':('strip_trust','check'),'assert・確認なし':('strip_trust','assume')},
 {'C・入口の確認だけ':ST('if(n>k||off>n)return false;if(n-off>m)return false;',''),'C・確認なし':ST('','')})
for t,T in (('u8','uint8_t'),('u32','uint32_t')):
  case('copy_'+t,(16,4096),f'void %s({T}*,size_t,const {T}*,size_t)',f'{T}*d=calloc(n,sizeof*d),*a=calloc(n,sizeof*a);','(F(d,n,a,n),d[0])',
   {'普通のPank（入口で長さを比べる）':(f'copy_{t}_plain','check'),'普通のPank（毎回比べる）':(f'copy_{t}_each','check'),'assert・確認なし':(f'copy_{t}_unch','assume'),'assert・確認なし（毎回の形）':(f'copy_{t}_unch_i','assume')},
   {'C・同じloop':CP(T,'',''),'C・毎回比べるloop':CP(T,'','if(i>=m)return;'),'C・生成Cと同じ組み方':f'void FN({T}*d,size_t m,const {T}*s,size_t n){{size_t i=0;for(;;){{if(i<n){{d[i]=s[i];i++;continue;}}else{{return;}}}}}}','C・memmove':f'void FN({T}*d,size_t m,const {T}*s,size_t n){{memmove(d,s,n*sizeof*d);}}'})
  case('fill_'+t,(16,4096),f'void %s({T}*,size_t,{T})',f'{T}*d=calloc(n,sizeof*d);','(F(d,n,7),d[0])',{'普通のPank':(f'fill_{t}_plain','check')},{'C・同じloop':f'void FN({T}*d,size_t n,{T} x){{for(size_t i=0;i<n;i++)d[i]=x;}}','C・生成Cと同じ組み方':f'void FN({T}*d,size_t n,{T} x){{size_t i=0;for(;;){{if(i<n){{d[i]=x;i++;continue;}}else{{return;}}}}}}'})
case('gather',(16,4096),'uint64_t %s(const uint32_t*,size_t,const uint32_t*,size_t)','uint32_t*a=calloc(n,4),*x=calloc(n,4);for(size_t i=0;i<n;i++){a[i]=rnd();x[i]=rnd()%n;}','F(a,n,x,n)',
 {'普通のPank（添字と和の確認）':('gather_plain','check'),'assert・確認あり':('gather_unch','check'),'assert・確認なし':('gather_unch','assume')},{'C・同じ確認':G('if(j>=k)return t;','if(t>UINT64_MAX-x)return t;'),'C・確認なし':G('','')})
case('alloc',(4,1024,65536,1048576),'uint32_t %s(size_t,uint32_t)','','F(n,7)',{'普通のPank（ゼロ埋め）':('alloc_plain','check'),'もしも：埋めない確保':('alloc_plain','malloc')},{'C・malloc':AL('vm(n*4)'),'C・calloc':AL('vc(n,4)')})
case('hash',(16,4096),'uint32_t %s(const uint8_t*,size_t)','uint8_t*a=malloc(n);for(size_t i=0;i<n;i++)a[i]=rnd();','F(a,n)',{'普通のPank（u64 で計算して % 2^32）':('hash_plain','check')},{'C・u32のまま':'uint32_t FN(const uint8_t*s,size_t n){uint32_t h=0;for(size_t i=0;i<n;i++)h=h*16777619u+s[i];return h;}'})
case('sum32',(16,4096),'int32_t %s(const int32_t*,size_t)','int32_t*a=malloc(n*4);for(size_t i=0;i<n;i++)a[i]=(int32_t)(rnd()%1000)-500;','F(a,n)',{'assert・確認あり':('sum32_unch','check'),'assert・確認なし':('sum32_unch','assume')},{'C・同じloop':'int32_t FN(const int32_t*s,size_t n){int32_t h=0;for(size_t i=0;i<n;i++)h+=s[i];return h;}','C・生成Cと同じ組み方':'int32_t FN(const int32_t*s,size_t n){int32_t h=0;size_t i=0;for(;;){if(i<n){h=(int32_t)((int64_t)h+s[i]);i++;continue;}else{return h;}}}'})
for k,T,b in (('div','int32_t','if(b[i]==-1)return;d[i]=a[i]/b[i];'),('rem_u32','uint32_t','d[i]=a[i]%b[i];'),('rem_i32','int32_t','d[i]=a[i]%b[i];'),('shr','uint32_t','d[i]=a[i]>>3;'),('add_i32','int32_t','d[i]=a[i]+b[i];'),('mul_u32','uint32_t','d[i]=a[i]*b[i];'),('max_i32','int32_t','d[i]=a[i]<b[i]?b[i]:a[i];'),('avg_u8','uint8_t','d[i]=(a[i]+b[i])/2;')):
  case('el_'+k,(4096,),f'void %s({T}*,size_t,const {T}*,size_t,const {T}*,size_t)',f'{T}*d=calloc(n,sizeof*d),*a=calloc(n,sizeof*a),*b=calloc(n,sizeof*b);for(size_t i=0;i<n;i++){{a[i]=rnd()%60000;b[i]=rnd()%200+1;}}','(F(d,n,a,n,b,n),d[n/2])',{'assert・確認なし':('el_'+k,'assume'),**({'もしも：0の確認を出さない':('el_'+k,'noguard'),'もしも：元の幅で割る':('el_'+k,'narrow'),'もしも：両方':('el_'+k,'both')} if k[:3] in ('div','rem') else {})},{'C・同じloop':f'void FN({T}*d,size_t n,const {T}*a,size_t m,const {T}*b,size_t k){{for(size_t i=0;i<n;i++){{{b}}}}}'})
def gen(nl,mode,fn):
    m={'malloc':'check','narrow':'assume','noguard':'assume','both':'assume'}.get(mode,mode)
    s=subprocess.run([NC,'--contracts='+m,str(D/(nl+'.nl'))],capture_output=True,text=True,check=True).stdout
    # the emitted span is {data,length}: the same registers as (T *, size_t)
    names=set(re.findall(r'^static [\w ]+? (nl_fn_\d+)\(',s,re.M)); core='nl_fn_10'; assert core in names
    s=re.sub(r'^static ([\w ]+? nl_fn_10\()',r'\1',s,flags=re.M).replace('nl_fn_10(',fn+'(').replace('int main(void)','static int unused_main(void)')
    if mode in ('narrow','noguard','both'):
        o=s
        if mode!='narrow': s=re.sub(r'nl_division_invalid_\d+ \? \(abort\(\), 0\) : ','',s); s=re.sub(r'\(nl_division_invalid_\d+ \? 1 : (nl_int_\w+)\)',r'\1',s); assert s!=o
        if mode!='noguard': s,k=re.subn(r'\(u?intmax_t\)(nl_int_\w+) ([/%]) \(u?intmax_t\)',r'\1 \2 ',s); assert k
    if mode=='malloc':
        o=s; s=s.replace('= calloc;','= nl_plain;').replace('static void *(*volatile nl_allocate_zeroed)','static void *nl_plain(size_t n, size_t z) { return malloc(n * z); }\nstatic void *(*volatile nl_allocate_zeroed)'); assert s!=o
    return s
MAIN='''
#include <stdio.h>
#include <time.h>
static uint32_t lcg=1; static uint32_t rnd(void){lcg=lcg*1664525u+1013904223u;return lcg>>8;}
static double now(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec*1e9+t.tv_nsec;}
int main(int c,char**v){size_t n=strtoul(v[1],0,10),reps=strtoul(v[2],0,10);uint64_t sum[%d]={0};DATA
 size_t k=CALLS(n);if(!k)k=1;
 for(size_t r=0;r<reps;r++)for(int q=0;q<%d;q++){int w=(int)((q+r)%%%d);double t=now();switch(w){%s}t=(now()-t)/(double)k;printf("%%d %%f\\n",w,t);}
 for(int i=1;i<%d;i++)if(sum[i]!=sum[0]){fprintf(stderr,"differs %%d\\n",i);return 1;}return 0;}
'''
rows=['例\t個数\tコンパイラ\t版\t1回(ns)\tCとの比（基準はCの最初の版）\t95%の幅\tCの最後の比較用との比']
rnd=random.Random(2520)
for name,(sizes,proto,data,call,pank,c) in CASES.items():
  if ONLY and name not in ONLY: continue
  vers=[(k,'c',v) for k,v in c.items()]+[(k,'p',v) for k,v in pank.items()]
  with tempfile.TemporaryDirectory() as t:
    t=pathlib.Path(t); fs=[]
    for i,(k,w,v) in enumerate(vers):
        (t/f'{i}.c').write_text(H+v.replace('FN',f'f{i}')+'\n' if w=='c' else gen(*v,f'f{i}'))
    n=len(vers); sw=''.join(f'case {i}:for(size_t e=0;e<k;e++)sum[{i}]+={call.replace("F(",f"f{i}(")};break;' for i in range(n))
    (t/'m.c').write_text(H+''.join((proto%f'f{i}')+';\n' for i in range(n))+(MAIN%(n,n,n,sw,n)).replace('DATA',data).replace('CALLS(n)','(400000/(n+50))' if name!='alloc' else '(2000000/(n+300))'))
    for cc in ('gcc-14','clang'):
        subprocess.run([cc,'-std=gnu17','-O3','-w','-falign-functions=64',*(str(t/f'{i}.c') for i in range(n)),str(t/'m.c'),'-o',str(t/'x')],check=True)
        for z in sizes:
            o=subprocess.run(['taskset','-c',CPU,str(t/'x'),str(z),REPS],capture_output=True,text=True); assert o.returncode==0,(name,cc,o.stderr)
            T=[[] for _ in range(n)]
            for l in o.stdout.splitlines(): a,b=l.split(); T[int(a)].append(float(b))
            for i,(k,w,v) in enumerate(vers):
                q=lambda idx,b: st.median(T[i][j] for j in idx)/st.median(T[b][j] for j in idx)
                al=range(int(REPS)); bs=sorted(q([rnd.randrange(int(REPS)) for _ in al],0) for _ in range(400))
                rows.append(f'{name}\t{z}\t{cc}\t{k}\t{st.median(T[i]):.1f}\t{q(al,0):.2f}\t{bs[10]:.2f}-{bs[389]:.2f}\t{q(al,1) if len(c)>1 else q(al,0):.2f}')
pathlib.Path(OUT).write_text('\n'.join(rows)+'\n'); print('\n'.join(rows))
