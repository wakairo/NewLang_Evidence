"""calls.py list DIR | run COMPILER OUT.json [NAME...]: functions that write into a buffer in order, called three times each, level upon level (#2567, #2591).
RECONSTRUCTED: the owner's nine-line original is not here. `original-form` is the reconstruction in #2567 issuecomment-8124645345.
A safe program must be accepted, and its C must leave the same bytes and give the same position as the model below, for buffers
that are too short, exact, and longer. An unsafe one must be refused."""
import sys,re,json,time,pathlib,subprocess,tempfile,resource,os
OUT='\nexport(c) fn go(nonnull s: span<write,u8>, at: usize) -> usize {'
PUT={ # the function at the bottom: text, and the model (True: written, None: the program stops)
 'assert':'fn put(s: span<write,u8>, at: usize, v: u8) -> usize { assert(at < len(s)); store(element(s, at), v); at + usize(1) }',
 'if':'fn put(s: span<write,u8>, at: usize, v: u8) -> usize { if (at < len(s)) { store(element(s, at), v); at + usize(1) } else { at } }',
 'return':'fn put(s: span<write,u8>, at: usize, v: u8) -> usize { if (at >= len(s)) { return at; } else { unit }; store(element(s, at), v); at + usize(1) }',
}
BAD={ # one step outside
 'none':'fn put(s: span<write,u8>, at: usize, v: u8) -> usize { store(element(s, at), v); if (at < len(s)) { at + usize(1) } else { at } }',
 'one-off':'fn put(s: span<write,u8>, at: usize, v: u8) -> usize { if (at <= len(s)) { store(element(s, at), v); at + usize(1) } else { at } }',
 'next':'fn put(s: span<write,u8>, at: usize, v: u8) -> usize { if (at >= len(s)) { return at; } else { unit }; store(element(s, at + usize(1)), v); at + usize(1) }',
}
START={'zero':('usize(0)',lambda at:0),'seven':('usize(7)',lambda at:7),'unknown':('at',lambda at:at)}
def levels(n,k,narrow=None):
    t='';
    for i in range(1,n+1):
        g='put' if i==1 else f'f{i-1}'; vs=['u8(%d)'%(j+1) for j in range(k)] if i==1 else ['v']*k
        lets=''.join(f'let a{j} = {g}({"part" if narrow==i and j else "s"}, {"at" if not j else f"a{j-1}"}{", "+vs[j] if i==1 else ""}); ' for j in range(k-1)); last=f'{g}({"part" if narrow==i else "s"}, {f"a{k-2}" if k>1 else "at"}{", "+vs[-1] if i==1 else ""})'
        cut={None:''}.get(narrow,'') if narrow!=i else 'if (len(s) == usize(0)) { return at; } else { unit }; let part = subspan(s, usize(0), len(s) - usize(1)); '
        t+=f'fn f{i}(s: span<write,u8>, at: usize) -> usize {{ {cut}{lets}{last} }}\n'
    return t
class Stop(Exception): pass
def model(kind,n,k,start,length,at,narrow=None):
    b=bytearray(length); 
    def put(m,p,v):
        if p>=m:
            if kind=='assert': raise Stop
            return p
        b[p]=v; return p+1
    def f(i,m,p):
        if i==0: raise 0
        q=m
        if narrow==i:
            if m==0: return p
            q=m-1
        for j in range(k):
            mm=q if narrow==i and (j or k==1) else m
            p=put(mm,p,j+1) if i==1 else f(i-1,mm,p)
        return p
    try: r=f(n,length,START[start][1](at))
    except Stop: return None
    return r,bytes(b)
def programs():
    P={}
    P['original-form']=dict(text="""fn put(s: span<write,u8>, at: usize) -> usize { assert(at < len(s)); store(element(s, at), u8(1)); at + usize(1) }
fn f1(s: span<write,u8>, at: usize) -> usize { let a = put(s, at); let b = put(s, a); put(s, b) }
fn f2(s: span<write,u8>, at: usize) -> usize { let a = f1(s, at); let b = f1(s, a); f1(s, b) }
fn f3(s: span<write,u8>, at: usize) -> usize { let a = f2(s, at); let b = f2(s, a); f2(s, b) }
fn f4(s: span<write,u8>, at: usize) -> usize { let a = f3(s, at); let b = f3(s, a); f3(s, b) }
fn f5(s: span<write,u8>, at: usize) -> usize { let a = f4(s, at); let b = f4(s, a); f4(s, b) }
export(c) fn go(nonnull s: span<write,u8>, at: usize) -> usize { f5(s, usize(0)) }
""",safe=True,n=5,k=3,kind='assert',start='zero',ones=True)
    for kind in PUT:
        for start in START:
            for n,k in ((3,3),(4,3),(5,3),(6,3),(7,3),(40,3),(8,2),(12,2),(1,60),(2,30)):
                if start=='seven' and n not in(5,6,40): continue
                P[f'{kind}-{start}-{n}x{k}']=dict(text=PUT[kind]+'\n'+levels(n,k)+OUT[1:]+f' f{n}(s, {START[start][0]}) }}\n',safe=True,n=n,k=k,kind=kind,start=start)
        for start in('zero','unknown'):
            for n in(5,6): P[f'{kind}-{start}-{n}x3-narrow']=dict(text=PUT[kind]+'\n'+levels(n,3,3)+OUT[1:]+f' f{n}(s, {START[start][0]}) }}\n',safe=True,n=n,k=3,kind=kind,start=start,narrow=3)
    for kind in BAD:
        for start in('zero','unknown'):
            for n in(2,5,6,40): P[f'bad-{kind}-{start}-{n}x3']=dict(text=BAD[kind]+'\n'+levels(n,3)+OUT[1:]+f' f{n}(s, {START[start][0]}) }}\n',safe=False)
    for start in('zero','unknown'):
        for n in(2,5,6,40):
            t=PUT['return']+'\n'+levels(n,3); a=START[start][0]
            # the position that comes back is used without a test; the buffer is narrowed in the middle and the old length is used
            P[f'bad-after-{start}-{n}x3']=dict(text=t+OUT[1:]+f' let n = f{n}(s, {a}); store(element(s, n), u8(9)); n }}\n',safe=False)
            P[f'after-{start}-{n}x3']=dict(text=t+OUT[1:]+f' let n = f{n}(s, {a}); if (n < len(s)) {{ store(element(s, n), u8(9)); }} else {{ unit }}; n }}\n',safe=True,n=n,k=3,kind='return',start=start,after=True)
            u=t.replace(f'fn f{n}(s: span<write,u8>, at: usize) -> usize {{ ',f'fn f{n}(s: span<write,u8>, at: usize) -> usize {{ if (len(s) == usize(0) || at >= len(s)) {{ return at; }} else {{ unit }}; let part = subspan(s, usize(0), len(s) - usize(1)); store(element(part, at), u8(9)); ')
            P[f'bad-narrow-{start}-{n}x3']=dict(text=u+OUT[1:]+f' f{n}(s, {a}) }}\n',safe=False)
            if n<40: # the exact count of the bytes that were written: known only by running every call
                w=3**n; P[f'exact-{start}-{n}x3']=dict(text=t+OUT[1:]+f' if (len(s) < usize({w}) || at > len(s) - usize({w})) {{ return usize(0); }} else {{ unit }}; let n = f{n}(s, {a}); assert(n > usize(0) && n <= len(s)); store(element(s, n - usize(1)), u8(9)); n }}\n',safe=True,n=n,k=3,kind='return',start=start,exact=w)
    return P
def run(c,out=None):
    f=tempfile.TemporaryFile(); t=time.time(); p=subprocess.Popen(c,stdout=subprocess.DEVNULL,stderr=f,preexec_fn=lambda:resource.setrlimit(resource.RLIMIT_CPU,(60,60)))
    _,st,ru=os.wait4(p.pid,0); p.returncode=os.waitstatus_to_exitcode(st); f.seek(0); e=f.read().decode(errors='replace')
    codes=re.findall(r'\[([A-Z0-9-]+)\]',e); return ('ok' if not p.returncode else codes[0] if codes else f'stopped {p.returncode}'),round(ru.ru_utime+ru.ru_stime,2),ru.ru_maxrss//1024
DRV='''#include "p.h"
#include <stdio.h>
#include <stdlib.h>
int main(int c,char**v){ size_t n=strtoull(v[1],0,10),at=strtoull(v[2],0,10); uint8_t*b=malloc(n?n:1),*z=b; for(size_t i=0;i<n;i++)b[i]=0;
 size_t r=go(z,n,at); printf("%zu ",r); for(size_t i=0;i<n;i++)printf("%02x",b[i]); puts("."); free(b); return 0; }'''
def values(comp,p,d):
    if p['n']>12: return 'not run'      # 3 to the 40th calls
    (d/'d.c').write_text(DRV); r=subprocess.run(['cc','-std=gnu17','-Wall','-Werror','-Wno-unused-function','-O1','-fsanitize=address,undefined','-fno-sanitize-recover=all','-I',str(d),str(d/'d.c'),str(d/'p.c'),'-o',str(d/'x')],capture_output=True,text=True)
    if r.returncode: return 'cc: '+r.stderr[:200]
    w=p['k']**p['n']; n=0
    for length in sorted({0,1,5,w-1,w,w+1,w+7,w+20}):
        for at in ((0,3) if p['start']!='unknown' else (0,1,5,length,length+3,2**64-1)):
            m=None
            if p.get('exact') and (length<w or at>length-w): m=(0,bytes(length))
            else: m=model(p['kind'],p['n'],p['k'],p['start'],length,at,p.get('narrow'))
            if m and not (p.get('exact') and m[0]==0):
                b=bytearray(m[1])
                if p.get('ones'): b=bytearray(1 if x else 0 for x in b)
                if p.get('after') and m[0]<length: b[m[0]]=9
                if p.get('exact'): b[m[0]-1]=9
                m=(m[0],bytes(b))
            r=subprocess.run([str(d/'x'),str(length),str(at)],capture_output=True,text=True); n+=1
            if m is None:
                if r.returncode!=-6 or 'anitizer' in r.stderr: return f'WRONG len {length} at {at}: must stop, {r.returncode} {r.stderr[:100]}'
            elif r.returncode or r.stdout.strip()!=f'{m[0]} {m[1].hex()}.': return f'WRONG len {length} at {at}: {r.returncode} {r.stdout[:60]} {r.stderr[:100]}'
    return f'{n} right'
def main():
    P=programs()
    if sys.argv[1]=='list':
        d=pathlib.Path(sys.argv[2]); d.mkdir(exist_ok=True)
        for k,p in P.items(): (d/f'{k}.nl').write_text(p['text'])
        print(len(P),'programs, safe',sum(p['safe'] for p in P.values())); return
    comp,out,names=sys.argv[2],sys.argv[3],sys.argv[4:]; res={}
    for k,p in P.items():
        if names and k not in names: continue
        d=pathlib.Path(tempfile.mkdtemp()); (d/'x.nl').write_text(p['text']); r=run([comp,'--check',str(d/'x.nl')]); v='-'; c=('-',0,0)
        if r[0]=='ok':
            c=run([comp,'--emit-c-library',str(d/'p'),str(d/'x.nl')]); v=values(comp,p,d) if p['safe'] and c[0]=='ok' else 'FALSE ACCEPTANCE' if not p['safe'] else '-'
        res[k]=dict(safe=p['safe'],check=r,c=c,values=v); subprocess.run(['rm','-rf',str(d)])
    json.dump(res,open(out,'w'),indent=0); S={k:v for k,v in res.items() if v['safe']}; B={k:v for k,v in res.items() if not v['safe']}
    print(f"safe {len(S)}: accepted {sum(v['check'][0]=='ok' for v in S.values())}, C {sum(v['c'][0]=='ok' for v in S.values())}, right values {sum('right' in v['values'] for v in S.values())}, wrong {sum('right' not in v['values'] and v['values'] not in('-','not run') for v in S.values())}")
    print(f"unsafe {len(B)}: refused {sum(v['check'][0]!='ok' for v in B.values())}; refused within 1 s {sum(v['check'][0]!='ok' and v['check'][1]<=1 for v in B.values())}")
    for k,v in res.items():
        if (v['check'][0]!='ok')==v['safe'] or 'right' not in v['values'] and v['values'] not in('-','not run') or v['check'][1]>1: print(' ',k,*v['check'],v['c'][0],v['values'])
main()
