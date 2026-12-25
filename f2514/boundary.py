# 境目の確認を、実際のヘッダから呼んで1つずつ見る。python3 boundary.py newlangc   期待と違えば !!!
import subprocess,sys,os,tempfile
K=sys.argv[1]
S='''export(c) fn sw(nonnull a: span<write,u32>, nonnull r: ref<write,u64>) -> usize { store(r, u64(9)); len(a) }
export(c) fn ss(nonnull a: span<write,u8>, nonnull b: span<read,u8>) -> usize { len(b) }
export(c) fn sd(nonnull a: span<write,u8>, nonnull b: span<read,i8>) -> usize { len(b) }
export(c) fn rr(nonnull a: ref<write,u32>, nonnull b: ref<read,u32>) -> u32 { store(a, u32(5)); read(b) }
export(c) fn rd(nonnull a: ref<read,u32>, nonnull b: ref<read,u32>) -> u32 { read(b) }
export(c) fn ar(nonnull a: ref<write,Array<u16,4>>, nonnull b: ref<read,Array<u16,4>>) -> unit { unit }
export(c) fn tx(nonnull cstr t: span<read,u8>, nonnull o: ref<write,u8>) -> usize { store(o, u8(0)); len(t) }
export(c) fn ts(nonnull cstr t: span<read,u8>, nonnull o: span<write,u8>) -> usize { len(t) }
export(c) fn os(a: Option<span<write,u64>>, x: Option<u64>, nonnull r: ref<write,u64>) -> usize { match x { None => { usize(100) }, Some(v) => { store(r, v); match a { None => { usize(7) }, Some(s) => { len(s) }, } }, } }
export(c) fn ot(cstr t: Option<span<read,u8>>) -> usize { match t { None => { usize(99) }, Some(s) => { len(s) }, } }
export(c) fn big(nonnull a: span<read,u64>) -> usize { len(a) }
export(c) fn bb(nonnull a: span<read,u8>) -> usize { len(a) }
'''
# expression, result or the number of the refusal
T=[('sw(u,4,&q)',4),('sw((uint32_t*)&q,1,&q)','4'),('sw((uint32_t*)&q+1,1,&q)','4'),('sw((uint32_t*)Q,2,&Q[1])',2),('sw((uint32_t*)Q,3,&Q[1])','4'),('sw((uint32_t*)&Q[1]+1,0,&Q[1])',0),('sw((uint32_t*)&Q[2],2,&Q[1])',2),('sw(0,0,&q)','1'),('sw(u,1,0)','1'),
('sw((void*)(c+1),1,&q)','5'),('sw((void*)(c+1),0,&q)',0),('sw(u,1,(void*)(c+4))','5'),('sw(u,((size_t)1<<62)+1,&q)','2'),('sw(u,SIZE_MAX,&q)','2'),('sw(u,(size_t)1<<61,&q)','2'),
('ss(c,8,c+1,4)',4),('ss(c,8,c,8)',8),('sd(c,8,(int8_t*)c+7,1)','4'),('sd(c,8,(int8_t*)c+8,1)',1),('sd(c,0,(int8_t*)c,1)',1),('sd(c+1,0,(int8_t*)c,4)',4),
('rr(u,u)','4'),('rr(u,u+1)',0),('rd(u,u)',0),('(ar(h,h+3),1)','4'),('(ar(h,h+4),1)',1),('(ar(h+3,h),1)','4'),
('tx("abc",c)',3),('tx((char*)t,t+2)','4'),('tx((char*)t,t+3)',3),('tx("",c)',0),('ts((char*)t,t,4)',3),('tx(0,c)','1'),
('os(0,SIZE_MAX,Q,&q)',7),('os(Q,0,Q,&q)',0),('os(Q,2,0,&q)',100),('os(Q,2,Q,Q+1)','4'),('os(Q,1,Q,Q+1)',1),('os(0,5,(void*)(c+4),&q)','5'),('os(Q,1,&q,&q)',1),('ot(0)',99),('ot("")',0),
('big((void*)(UINTPTR_MAX-7),1)','3'),('big((void*)(UINTPTR_MAX-15),1)',1),('big((void*)(UINTPTR_MAX-7),0)',0),('big(Q,PTRDIFF_MAX/8+1)','2'),('bb((void*)UINTPTR_MAX,1)','3'),('bb((void*)UINTPTR_MAX,0)',0),('bb((void*)16,(size_t)PTRDIFF_MAX)',2**63-1),('bb((void*)16,(size_t)PTRDIFF_MAX+1)','2')]
bad=n=0
for mode in ('check','assume'):
    for cc,fl in (('gcc-14','-O2'),('gcc-14','-O3 -flto'),('clang','-O3'),('gcc-14','-O1 -fsanitize=address,undefined')):
        with tempfile.TemporaryDirectory() as d:
            open(d+'/x.nl','w').write(S); q=subprocess.run([K,f'--contracts={mode}','--emit-c-library',d+'/x',d+'/x.nl'],capture_output=True,text=True)
            if q.returncode: print('EMIT',mode,q.stderr[:300]); bad+=1; continue
            open(d+'/m.c','w').write('#include "x.h"\n#include <stdio.h>\n#include <stdlib.h>\nint main(int n,char**v){_Alignas(16) static uint32_t u[8];static uint64_t q,Q[4];_Alignas(16) static uint8_t c[16],t[8]="abc";static uint16_t h[16];(void)n;size_t r=0;switch(atoi(v[1])){'+''.join(f'case {i}: r={e}; break;' for i,(e,_) in enumerate(T))+'}printf("%zu\\n",r);}')
            g=subprocess.run([cc,'-std=c17','-w',*fl.split(),d+'/m.c',d+'/x.c','-o',d+'/m'],capture_output=True,text=True)
            if g.returncode: print('CC',cc,g.stderr[:300]); bad+=1; continue
            for i,(e,w) in enumerate(T):
                p=subprocess.run([d+'/m',str(i)],capture_output=True,text=True); n+=1
                got=int(p.stdout) if p.returncode==0 else (p.stderr.split(': ')[3] if p.stderr.startswith('NewLang') and p.returncode==-6 else 'rc%d %s'%(p.returncode,p.stderr[:200]))
                if got!=w: bad+=1; print('!!!',mode,cc,fl,e,'want',w,'got',got)
print(n,'calls,',bad,'differ')
