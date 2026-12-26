# 第14回（#2535）：同じ物の二重渡しを、Cを呼ぶ直前に止めるか。受理された時だけ意味がある。python3 ccall_run.py newlangc
# 1本ずつ、Cの側の関数が始まったら "CALLED" を書く。stop は、CALLED の前に異常終了すること。go は CALLED が出て正常に終わること。
import sys,subprocess,tempfile
DECL='''extern(c) type List;
extern(c) type Item;
unchecked extern(c) fn ltwo(a: ref<write,List>, b: ref<read,List>) -> unit;
unchecked extern(c) fn lrr(a: ref<read,List>, b: ref<read,List>) -> unit;
unchecked extern(c) fn litem(a: ref<write,List>, b: ref<read,Item>) -> unit;
unchecked extern(c) fn lput(l: ref<write,List>, d: span<read,u8>) -> unit;
unchecked extern(c) fn lread(l: ref<read,List>, d: span<read,u8>) -> unit;
unchecked extern(c) fn mv(d: span<write,u8>, s: span<read,u8>) -> unit;
unchecked extern(c) fn oo(d: Option<span<write,u8>>, s: Option<span<read,u8>>) -> unit;
unchecked extern(c) fn wide(d: span<write,u32>, s: span<read,u8>) -> unit;
'''
L='nonnull l: ref<write,List>'; X='nonnull x: span<write,u8>'; Y='nonnull y: span<read,u8>'
# name: (params, body, C arguments, what must happen)   s: struct List, b: uint8_t[8], w: uint32_t[4]
C={
'list-twice':(L,'ltwo(l, l)','&s','stop'),
'list-twice-read':(L,'lrr(l, l)','&s','go'),
'list-helper':(L,'h(l, l)','&s','stop'),
'span-twice':(X,'mv(x, x)','b,8','stop'),
'span-twice-empty':(X,'mv(x, x)','b,0','go'),
'span-shift':(X,'if (len(x) == usize(8)) { mv(subspan(x, usize(0), usize(5)), subspan(x, usize(4), usize(4))) } else { unit }','b,8','stop'),
'span-touch':(X,'if (len(x) == usize(8)) { mv(subspan(x, usize(0), usize(4)), subspan(x, usize(4), usize(4))) } else { unit }','b,8','go'),
'entry-overlap':(X+', '+Y,'mv(x, y)','b,8,b+7,1','stop'),   # the entry lets two spans of one type overlap
'entry-apart':(X+', '+Y,'mv(x, y)','b,4,b+4,4','go'),
'entry-same-start':(X+', '+Y,'mv(x, y)','b,4,b,0','go'),
'option-both':(X+', '+Y,'oo(Option<span<write,u8>>::Some(x), Option<span<read,u8>>::Some(y))','b,4,b+3,2','stop'),
'option-none':(X+', '+Y,'oo(Option<span<write,u8>>::None, Option<span<read,u8>>::Some(y))','b,4,b+3,2','go'),
'heap-twice':('n: usize','match try_heap_array<u8>(n) { None => { unit }, Some(d) => { loan_write(d) { |r| let t = array_span(r); mv(t, t) }; release_heap(d) }, }','8','stop'),
# 新しい規則（先頭の1バイト）
'list-in-span/new':(L+', '+Y,'lput(l, y)','&s,(uint8_t*)&s,sizeof s','stop'),
'list-first-byte/new':(L+', '+Y,'lput(l, y)','&s,(uint8_t*)&s,1','stop'),
'list-item-same-address/new':(L+', nonnull i: ref<read,Item>','litem(l, i)','&s,(const Item*)&s','stop'),
'list-read-in-span/new':('nonnull l: ref<read,List>, '+Y,'lread(l, y)','&s,(uint8_t*)&s,sizeof s','go'),
'list-second-byte (約束でしか防げない)':(L+', '+Y,'lput(l, y)','&s,(uint8_t*)&s+1,1','go'),
}
def main(K):
    bad=0
    for mode in('check','assume'):
        for n,(p,b,a,want) in C.items():
            with tempfile.TemporaryDirectory() as d:
                w=lambda f,t:open(f'{d}/{f}','w').write(t)
                w('prod.h','#pragma once\n#include <stdint.h>\n#include <stddef.h>\ntypedef struct List { uint64_t v[4]; } List; typedef struct Item { uint64_t v; } Item;\n'
                  'void ltwo(List*,const List*); void lrr(const List*,const List*); void litem(List*,const Item*); void lput(List*,const uint8_t*,size_t); void lread(const List*,const uint8_t*,size_t); void mv(uint8_t*,size_t,const uint8_t*,size_t); void oo(uint8_t*,size_t,const uint8_t*,size_t); void wide(uint32_t*,size_t,const uint8_t*,size_t);\n')
                w('i.nl',DECL+'fn h(a: ref<write,List>, b: ref<read,List>) -> unit { ltwo(a, b) }\nexport(c) fn go('+p+') -> unit { '+b+' }\n')
                q=subprocess.run([K,'--emit-c-library',d+'/u',d+'/i.nl','--c-header','prod.h','--contracts='+mode],capture_output=True,text=True)
                if q.returncode: r='refused '+q.stderr[q.stderr.find('['):][:40]; good=want=='stop'
                else:
                    w('host.c','#include "prod.h"\n#include "u.h"\n#include <unistd.h>\n#define F(n,a) void n a { write(1,"CALLED",6); }\nF(ltwo,(List*a,const List*b)) F(lrr,(const List*a,const List*b)) F(litem,(List*a,const Item*b)) F(lput,(List*a,const uint8_t*b,size_t c)) F(lread,(const List*a,const uint8_t*b,size_t c)) F(mv,(uint8_t*a,size_t b,const uint8_t*c,size_t e)) F(oo,(uint8_t*a,size_t b,const uint8_t*c,size_t e)) F(wide,(uint32_t*a,size_t b,const uint8_t*c,size_t e))\nint main(void){ static List s; static uint8_t b[8]; go('+a+'); return 0; }\n')
                    q=subprocess.run(f'gcc-14 -std=gnu17 -O2 -w -I{d} {d}/host.c {d}/u.c {d}/u_extern.c -o {d}/x',shell=True,capture_output=True,text=True)
                    if q.returncode: r='cc '+q.stderr[:300]; good=False
                    else: q=subprocess.run([d+'/x'],capture_output=True,text=True); r=f'exit {q.returncode} {q.stdout}'; good=(q.returncode!=0 and 'CALLED' not in q.stdout) if want=='stop' else (q.returncode==0 and 'CALLED' in q.stdout)
                bad+=not good; print('   ' if good else '!!!',mode,n,want,'|',r)
    print(2*len(C),'runs, wrong',bad)
if __name__=='__main__': main(sys.argv[1])
