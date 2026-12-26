import subprocess
S={'u8':(1,'uint8_t'),'i8':(1,'int8_t'),'u32':(4,'uint32_t'),'i32':(4,'int32_t'),'u64':(8,'uint64_t'),'i64':(8,'int64_t'),'usize':(8,'size_t'),'bool':(1,'bool')}
C=[('tok_t','type:u32 start:i32 end:i32 size:i32',1),('struct tok','type:u32 start:i32 end:i32 size:i32',1),('tokp_t','type:u32 start:i32 end:i32 size:i32 parent:i32',1),
('tokp_t','type:u32 start:i32 end:i32 size:i32',0),('tok_t','type:i32 start:i32 end:i32 size:i32',0),('tok_t','type:u32 end:i32 start:i32 size:i32',0),
('struct hid','a:u8 b:u32',0),('struct hid','a:u8 hidden:u8 b:u32',1),('struct tail','b:u32 a:u8',0),('struct pf','n:usize p:u64',0),('struct pf','n:usize',0),
('struct up','n:usize p:u64','数の番地'),('struct un','n:usize a:u64',0),('struct bf','a:u32 b:u32',0),('struct vol','a:u32 b:u32',0),('struct pk','a:u8 b:u32',0),('struct al','a:u32 b:u32',0),
('struct flex','n:u32',0),('struct uonly','a:u64','共用体だけ'),('struct flex0','n:u32','末尾の配列0'),('struct arr','n:u32 d:u32',0),('struct ll','a:i64',0),('struct ch','a:u8 b:u8 c:i8',1),('struct sk','a:i32',1),('struct bo','a:bool b:u32',1),('struct fl','a:u32',0),('struct at','a:u32',0),('struct order','a:u32 b:u32',0)]
def src(t,fs):
    fs=[f.split(':') for f in fs.split()]; o=0;al=1; L=['#include "h.h"',f'typedef {t} T;']
    for n,v in fs:
        s,c=S[v]; o=(o+s-1)//s*s; al=max(al,s)
        g=f'char*:1, signed char*:1, unsigned char*:1' if v in('u8','i8') else f'{c}*:1'
        L+=[f'_Static_assert(offsetof(T,{n})=={o},"offset {n}");',f'_Static_assert(_Generic(&((T*)0)->{n}, {g}, default:0),"type {n}");']; o+=s
    o=(o+al-1)//al*al
    L+=[f'_Static_assert(sizeof(T)=={o},"size");',f'_Static_assert(_Alignof(T)=={al},"align");',
     '#pragma GCC diagnostic push','#pragma GCC diagnostic error "-Wmissing-field-initializers"','#pragma GCC diagnostic error "-Wmissing-braces"',
     'static inline __attribute__((unused)) T nl_all(void) { return (T){'+','.join('1' for _ in fs)+'}; }','#pragma GCC diagnostic pop',
     '#pragma GCC diagnostic push','#pragma GCC diagnostic error "-Wpedantic"','extern T nl_two[2];','#pragma GCC diagnostic pop']
    return '\n'.join(L)+'\n'
if __name__!='__main__': C=[]
for t,fs,want in C:
    open('x.c','w').write(src(t,fs)); r=[]
    for cc in('gcc-14','clang-18'):
        p=subprocess.run([cc,'-std=gnu17','-I.','-c','x.c','-o','/dev/null'],capture_output=True,text=True); e=[l for l in p.stderr.splitlines() if 'error' in l]
        r.append('通る' if p.returncode==0 else '止まる:'+e[0].split('error:')[1][:60])
    ok=[x=='通る' for x in r]; f='' if want not in(0,1) or ok==[bool(want)]*2 else '  <<<<'
    print(t,'|',fs,'|',want,'|',*r,f,sep='  ')
