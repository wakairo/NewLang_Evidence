"""carriers x carriers x consumers x types; each with a source one step too wide."""
import itertools,subprocess as sp,sys,os,concurrent.futures as cf
TY={'u8':(0,255),'i8':(-128,127),'u16':(0,65535),'usize':(0,2**64-1),'i32':(-2**31,2**31-1),'i64':(-2**63,2**63-1),'u32':(0,2**32-1),'i16':(-2**15,2**15-1)}
def L(T,v): return f'{T}({v})'
# name -> (declarations, statements); i is the input name, o the output name. K: a literal inside the range
C={
 'copy':('','let O = I;'),
 'ifsame':('','let O = if (c) { I } else { I };'),
 'ifconst':('','let O = if (c) { I } else { K };'),
 'if3':('','let O = if (c) { K } else { if (x == K) { I } else { I } };'),
 'matchval':('sum M { MA, MB(T), MC }\n','let Os = if (c) { M::MA } else { M::MC }; let O = match Os { MA => { I }, MB(v) => { K }, MC => { K } };'),
 'struct':('struct S1 { a: T, b: T }\n','let Op = S1 { a: I, b: x }; let O = Op@a;'),
 'field2':('struct S2 { z: bool, y: u16, a: T }\n','let Op = S2 { z: c, y: u16(7), a: I }; let Oq = Op; let O = Oq@a;'),
 'structjoin':('struct S3 { a: T, b: T }\n','let Op = if (c) { S3 { a: I, b: x } } else { S3 { a: K, b: x } }; let O = Op@a;'),
 'nested':('struct S4 { a: T, b: T }\nstruct S5 { h: u8, s: S4 }\n','let Op = S4 { a: x, b: I }; let Oq = S5 { h: u8(1), s: Op }; let Or = Oq@s; let O = Or@b;'),
 'fieldstore':('struct S6 { a: T, b: T }\n','let Op = S6 { a: x, b: x }; if (c) { loan_write(Op@b) { |r| store(r, I) } } else { loan_write(Op@b) { |r| store(r, K) } }; let O = Op@b;'),
 'sum':('sum U1 { A1, B1(T) }\n','let Os = U1::B1(I); let O = match Os { A1 => { K }, B1(v) => { v } };'),
 'sumjoin':('sum U2 { A2, B2(T), C2(T) }\n','let Os = if (c) { U2::B2(I) } else { U2::B2(K) }; let O = match Os { A2 => { K }, B2(v) => { v }, C2(v) => { K } };'),
 'sumother':('sum U3 { A3, B3(T), C3(T) }\n','let Os = if (c) { U3::B3(I) } else { if (x == K) { U3::A3 } else { U3::C3(K) } }; let O = match Os { A3 => { K }, B3(v) => { v }, C3(v) => { v } };'),
 'option':('fn op(i: T, c: bool) -> Option<T> { if (c) { return Option<T>::None; } else { unit }; Option<T>::Some(i) }\n','let Os = op(I, c); let O = match Os { None => { K }, Some(v) => { v } };'),
 'result':('fn re(i: T, c: bool) -> Result<T, u8> { if (c) { Result<T, u8>::Err(u8(3)) } else { Result<T, u8>::Ok(i) } }\n','let O = match re(I, c) { Ok(v) => { v }, Err(e) => { K } };'),
 'sumstruct':('struct S7 { a: T, b: bool }\nsum U4 { A4, B4(S7) }\n','let Op = S7 { a: I, b: c }; let Os = if (c) { U4::A4 } else { U4::B4(Op) }; let O = match Os { A4 => { K }, B4(v) => { v@a } };'),
 'ret':('fn rt(i: T) -> T { i }\n','let O = rt(I);'),
 'ret2':('fn r1(i: T) -> T { let j = i; j }\nfn r2(i: T, c: bool) -> T { if (c) { return r1(i); } else { unit }; i }\n','let O = r2(I, c);'),
 'retstruct':('struct S8 { a: T, b: T }\nfn rs(i: T, x: T) -> S8 { S8 { a: x, b: i } }\n','let Op = rs(I, x); let O = Op@b;'),
 'refread':('','let Ov = I; let O = loan_read(Ov) { |r| read(r) };'),
 'refcall':('fn rd(r: ref<read,T>) -> T { read(r) }\n','let Ov = I; let O = loan_read(Ov) { |r| rd(r) };'),
 'place':('','let O = x; if (c) { loan_write(O) { |r| store(r, I) } } else { loan_write(O) { |r| store(r, K) } };'),
 'onearm':('','let O = K; if (c) { loan_write(O) { |r| store(r, I) } } else { unit };'),
 'callstore':('fn st(r: ref<write,T>, i: T) -> unit { store(r, i) }\n','let O = x; loan_write(O) { |r| st(r, I) };'),
 'bmatch':('sum U5 { A5, B5(T) }\n','let Os = if (c) { U5::A5 } else { U5::B5(I) }; let O = loan_read(Os) { |r| match r { A5 => { K }, B5(v) => { read(v) } } };'),
 'bwrite':('sum U6 { A6, B6(T) }\n','let Os = if (c) { U6::A6 } else { U6::B6(x) }; loan_write(Os) { |r| match r { A6 => { unit }, B6(v) => { store(v, I) } } }; let O = match Os { A6 => { K }, B6(v) => { v } };'),
 'block':('','let O = { let t = I; t };'),
 'array':('','let Oa = Array<T,2>{I, x}; let O = Oa; '),
 'loopkeep':('','let O = I; let Ol = loop (n = usize(0)) { if (n < usize(3)) { continue(n + usize(1)); } else { break n; } };'),
 'loopbreak':('','let O = loop (n = usize(0)) { if (n < usize(3)) { continue(n + usize(1)); } else { break I; } };'),
 'heap':('','let O = match try_allocate_one<T>() { None => { K }, Some(grant) => { let OneBacking { allocation, raw } = grant; let slot = into_slot<T>(raw); let life = lifetime_domain(); let cell = loan_read(life) { |s| initialize(slot, I, s) }; let old = loan_read(life) { |s| read(ref_from_ptr(read, cell, s)) }; let taken = loan_exclusive_read(life) { |z| destroy(cell, z) }; let back = erase_slot<T>(taken); finalize_domain(life); deallocate(allocation, back); old } };'),
}
del C['array']
def consumers(T):
    lo,hi=TY[T]; s=lo<0
    r={'add':(lo if s else 0,hi-1,'%s + '+L(T,1),lambda v:v+1),'sub':(lo+1,hi,'%s - '+L(T,1),lambda v:v-1),
       'mul':(-5 if s else 0,hi//2,'%s * '+L(T,2),lambda v:v*2),
       'div':(1,hi,L(T,100)+' / %s',lambda v:100//v),'rem':(1,hi,L(T,100)+' %% %s',lambda v:100%v)}
    if s: r['divneg']=(lo+1,hi,'%s / '+L(T,-1),lambda v:-v); r['minover']=(lo,-2,L(T,lo)+' / %s',None)
    if T=='usize': r['index']=(0,3,'loan_read(tab) { |r| read(element(array_span(r), %s)) }',lambda v:v)
    n={'u16':'u8','usize':'u8','i32':'i8','i64':'i16','u32':'u16','i16':'i8'}.get(T)
    if n: r['conv']=(TY[n][0],TY[n][1],n+'(%s)',lambda v:v)
    return r
def out(T,c):
    n={'u16':'u8','usize':'u8','i32':'i8','i64':'i16','u32':'u16','i16':'i8'}.get(T)
    return n if c=='conv' else 'u8' if c=='index' else T
def prog(T,cons,chain,wide,src):
    lo,hi,ex,fn=consumers(T)[cons]; tl,th=TY[T]; k=max(lo,min(hi,2))
    if cons=='minover': k=-2
    if wide:
        if cons in('add','mul','conv','index','minover'): hi+=1
        else: lo-=1
    decl='';body='';cur='i0'
    for n,c in enumerate(chain):
        d,s=C[c]; o='o%d'%(n+1)
        dd=d.replace('T',T) if 0 else d
        import re
        dd=re.sub(r'\bT\b',T,d); ss=re.sub(r'\bT\b',T,s); ss=re.sub(r'\bO(?=[a-jl-z]?\b)',o,ss); ss=re.sub(r'\bI\b',cur,ss); ss=re.sub(r'\bK\b',L(T,k),ss)
        if dd not in decl: decl+=dd
        body+=ss+' '; cur=o
    R=out(T,cons); z=L(R,0); tab='let tab = Array<u8,4>{u8(0),u8(1),u8(2),u8(3)}; ' if cons=='index' else ''
    fin=ex%cur
    if src=='if':
        e='x'
        if hi<th: e='if (%s < x) { %s } else { %s }'%(L(T,hi),L(T,hi),e)
        if lo>tl: e='if (x < %s) { %s } else { %s }'%(L(T,lo),L(T,lo),e)
        f=f'let i0 = {e}; {tab}{body}{fin}'
    else:
        f=f'let i0 = x; {tab}{body}{fin}'
        if hi<th: f='if (x <= %s) { %s } else { %s }'%(L(T,hi),f,z)
        if lo>tl: f='if (%s <= x) { %s } else { %s }'%(L(T,lo),f,z)
    p=decl+f'fn f(x: {T}, c: bool) -> {R} {{ {f} }}\n'
    return p
def main_of(T,cons,args):
    return 'fn main() -> unit { '+''.join(f'let q{i} = f({L(T,x)}, {"true" if c else "false"}); ' for i,(x,c) in enumerate(args))+'unit }\n'
if __name__=='__main__':
    BIN=sys.argv[1]; D='/tmp/w/pg/'; part=sys.argv[2]
    jobs=[]; types=list(TY); names=list(C); n=0
    if part=='single':
        for T in types:
            for cons in consumers(T):
                for ch in names: jobs.append((T,cons,(ch,),'if' if (n:=n+1)%2 else 'path'))
    else:
        for a in names:
            for b in names:
                T=types[n%len(types)]; cs=list(consumers(T)); jobs.append((T,cs[(n//len(types))%len(cs)],(a,b),'if' if n%2 else 'path')); n+=1
    def one(j):
        T,cons,ch,src=j; r=[]
        for wide in(0,1):
            f=D+'_'.join([T,cons,*ch,src,str(wide)])+'.nl'
            lo,hi=TY[T]; a=[] if wide else [(v,c) for v in(lo,0,1,2,hi//2,hi) for c in(1,0)]
            open(f,'w').write(prog(T,cons,ch,wide,src)+main_of(T,cons,a)); p=sp.run([BIN,f],capture_output=True,text=True)
            r.append((p.returncode,p.stderr.split('error')[-1].split('\n')[0][:110]))
        return j,r
    ok=0; bad=[]
    from collections import Counter
    X=Counter()
    with cf.ThreadPoolExecutor(4) as ex:
        for j,r in ex.map(one,jobs):
            if r[0][0]==0 and r[1][0]!=0 and 'nternal' not in r[1][1]: ok+=1
            else: bad.append((j,r)); X[('POS ' if r[0][0] else 'NEG ')+(r[0][1] if r[0][0] else 'accepted')]+=1; X[' '.join(j[2])]+=1; X[j[0]+' '+j[1]]+=1
    print('ok',ok,'bad',len(bad)); print(*X.most_common(40),sep='\n')
    for j,r in bad[:int(sys.argv[3]) if len(sys.argv)>3 else 10]: print(j,r)
