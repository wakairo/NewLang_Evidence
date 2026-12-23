"""usage: loopmeta.py BIN START N. For every loopfuzz program: the verdict and code stay
the same after renaming, adding unrelated declarations and reversing formals with
actuals; and a loop is rejected only if its body alone, with unknown starting
values, is rejected too."""
import re,sys,subprocess,os; sys.path.insert(0,'/tmp/w'); import loopfuzz as L
from concurrent.futures import ThreadPoolExecutor
def chk(bin,src,n):
    f=f'/tmp/w/meta/{n}.nl'; open(f,'w').write(src)
    r=subprocess.run([bin,'--check',f],capture_output=True,text=True); os.remove(f)
    m=re.search(r'error\((\w+)\)\[([\w-]+)\]',r.stderr); return m.groups() if m else ('ok' if r.returncode==0 else r.returncode)
def rename(s):
    keep={'fn','main','unit','struct','sum','let','loop','if','else','match','continue','break','return','loan_write','loan_read','store','read','replace','ref','write','u8','usize','assert','element','array_span','Array'}
    return re.sub(r'\b[A-Za-z_]\w*\b',lambda m:m[0] if m[0] in keep else ('Zq' if m[0][0].isupper() else 'zq')+m[0][::-1].replace('_','k')+'w',s)
def split(t):
    o=[];d=0;c=''
    for ch in t:
        d+=(ch in '(<{[')-(ch in ')>}]')
        if ch==',' and d==0: o.append(c.strip()); c=''
        else: c+=ch
    return o+[c.strip()]
def flip(s):
    for fn in('f','g'):
        out='';i=0
        for m in re.finditer(r'\b%s\('%fn,s):
            if m.start()<i: continue
            j=m.end();d=1
            while d: d+=(s[j]=='(')-(s[j]==')'); j+=1
            out+=s[i:m.end()]+', '.join(reversed(split(s[m.end():j-1])))+')'; i=j
        s=out+s[i:]
    return s
def exits(b): return any(q[0]=='exit' or any(isinstance(z,list) and exits(z) for z in q) for q in b)
def one(a):
    bin,seed=a; p=L.gen(seed); out=[]; ins=[(1,2,[0]*10)]
    for m in L.MODES:
        if p['sums'] and m in('refs','fieldrefs'): continue
        s=L.render(p,m,ins); v=chk(bin,s,f'{seed}{m}')
        for n,t in(('rename',rename(s)),('extra','struct Un { q: usize, r: u8 }\nsum Us { X, Y(Un) }\nfn un(z: u8) -> u8 { z }\n'+s),('flip',flip(s))):
            w=chk(bin,t,f'{seed}{m}')
            if w!=v: out.append((seed,m,n,v,w))
        if m=='outer' and v!='ok' and not exits(p['body']):
            for k in range(3): s=s.replace(re.search(r'let v%d = ([^;]*);'%k,s)[0],f'let v{k} = h{k};',1)
            s=s.replace('fn f(','fn f(h0: u8, h1: u8, h2: u8, ',1).replace('= f(','= f(u8(1), u8(1), u8(1), ').replace('{ f(','{ f(u8(1), u8(1), u8(1), ')
            t=re.sub(r'loop \(i = usize\(0\)\) \{ if \(i < k\) \{','let i = k; if (i < usize(9)) {',s,count=1)
            t=re.sub(r'continue\(i \+ usize\(1\)\); \} else \{\s*break unit; \} \}',' unit } else { unit }',t,count=1)
            t=re.sub(r'let s = S::[^;]*;','let s = hs;',t,count=1) if p['sums'] else t
            if p['sums']: t=t.replace('fn f(','fn f(hs: S, ',1).replace('= f(','= f(S::A, ').replace('{ f(','{ f(S::A, ')
            w=chk(bin,t,f'{seed}{m}')
            if w=='ok': out.append((seed,m,'LOOPONLY',v,w))
            elif w!=v: out.append((seed,m,'loopcode',v,w))
    return out
os.makedirs('/tmp/w/meta',exist_ok=True); n=0
with ThreadPoolExecutor(4) as ex:
    for o in ex.map(one,[(sys.argv[1],s) for s in range(int(sys.argv[2]),int(sys.argv[2])+int(sys.argv[3]))]):
        n+=1
        for x in o: print(*x,flush=True)
print('programs',n)
