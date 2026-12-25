"""Machine code of one-line functions (Pank vs C) and what happens when the promise is false.  usage: small.py NEWLANGC NLDIR"""
import sys,subprocess,tempfile,pathlib
sys.argv=['x',sys.argv[1],sys.argv[2],'1','1','/dev/null','none']
s=open(pathlib.Path(__file__).with_name('speed.py') if '__file__' in globals() else 'speed.py').read(); exec(s[:s.index("MAIN='''")])
import re
def asm(src,cc):
    r=subprocess.run([cc,'-std=gnu17','-O3','-w','-fcf-protection=none','-fno-asynchronous-unwind-tables','-S','-o','-','-x','c','-'],input=src,capture_output=True,text=True,check=True).stdout
    b=r[r.index('\nff:')+1:]; b=b[:b.index('.size\tff')]
    return [re.sub(r'\s+',' ',l.split('#')[0].strip()) for l in b.splitlines()[1:] if l.strip() and (not l.strip().startswith(('.','#')))]
Z=[('add_u32_unch','uint32_t ff(uint32_t a,uint32_t b){return a+b;}'),('add3_unch','size_t ff(size_t a,size_t b){return a+b;}'),('sub_unch','size_t ff(size_t a,size_t b){return a-b;}'),
('mul_u32_wide','uint32_t ff(uint32_t a,uint32_t b){return a*b;}'),('i32_add_wide','int32_t ff(int32_t a,int32_t b){return a+b;}'),('i32_mul_wide','int32_t ff(int32_t a,int32_t b){return a*b;}'),
('wrap_u32','uint32_t ff(uint32_t a,uint32_t b){return a+b;}'),('mulwrap_u32','uint32_t ff(uint32_t a,uint32_t b){return a*b;}'),('narrow_unch','uint8_t ff(uint32_t a){return a;}'),('narrow_trunc','uint8_t ff(uint32_t a){return a;}'),
('usize_to_u32','uint32_t ff(size_t a){return a;}'),('i32_to_i64','int64_t ff(int32_t a){return a;}'),('i2u','uint32_t ff(int32_t a){return a;}'),('u32bits_to_i32','int32_t ff(uint32_t a){return a;}'),
('rem_i32','int32_t ff(int32_t a,int32_t b){return a/b;}'),('shr_v','uint32_t ff(uint32_t a,size_t n){return a>>n;}'),('and_mask','uint32_t ff(uint32_t a){return a&15;}'),('shl_mul','uint32_t ff(uint32_t a){return a<<3;}'),*((f'{n}_{t}',f'{c} ff({c} a,{c} b){{{z} return a{o}b;}}') for t,c in (('i8','int8_t'),('i16','int16_t'),('i32','int32_t'),('i64','int64_t'),('u8','uint8_t'),('u16','uint16_t'),('u32','uint32_t'),('u64','uint64_t')) for o,n in (('/','div'),('%','rem')) for z in ('if(b==-1)return 0;' if t[0]=='i' and o=='/' else '',)),
('unreach','uint32_t ff(uint32_t a){if(a<3)return a;__builtin_unreachable();}')]
for n,c in Z:
    for cc in ('gcc-14','clang'):
        p,q=asm(gen(n,'assume','ff'),cc),asm(H+c,cc)
        print(n,cc,'same' if sorted(p)==sorted(q) else f'DIFF pank={p} c={q}',sep='\t')
print('--- false promises')
def broken(n,mode,proto,body):
    with tempfile.TemporaryDirectory() as t:
        src=gen(n,mode,'ff')+'\n'+H+'#include <stdio.h>\nint main(void){'+body+'}\n'
        open(t+'/a.c','w').write(src)
        for fl in (['-O3'],['-O1','-fsanitize=address,undefined']):
            subprocess.run(['gcc-14','-std=gnu17','-w',*fl,t+'/a.c','-o',t+'/a'],check=True)
            r=subprocess.run([t+'/a'],capture_output=True,text=True); m=re.search(r'AddressSanitizer: \S+|runtime error.*|NewLang: .*',r.stderr)
            print(n,mode,fl[-1],'exit',r.returncode,r.stdout.strip(),m.group(0) if m else '',sep='\t')
for mode in ('check','assume'):
    broken('marks_trust',mode,'','uint8_t*a=malloc(3);memcpy(a,"ab%",3);nl_read_span_type_6 s={a,3};printf("%zu",ff(s));')
    broken('copy_u8_unch',mode,'','uint8_t*a=calloc(8,1),*b=calloc(4,1);nl_read_span_type_6 s={a,8};nl_write_span_type_6 d={b,4};ff(d,s);printf("done");')
    broken('i32_add_wide',mode,'','printf("%d",ff(2147483647,1));')
    broken('narrow_unch',mode,'','printf("%d",ff(300));')
