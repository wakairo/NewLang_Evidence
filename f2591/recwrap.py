#!/usr/bin/env python3
# newlangc の代わりに使う。source の普通の関数 f を、f（輪につながる普通の関数）と f__x（自分を1回呼んでから元の本体を動かす輪）に替えて検査する（PR 2592）
# 元の形を断るのに、替えた形を受理した時は、両方を RW_LOG の下に残す。呼出しは署名だけを見るので、受理が増えるのは、疑って見る所
#   RW_REAL=/本物/newlangc RW_LOG=/tmp/rw [RW_DEEP=1] python3 道具.py recwrap.py …     RW_DEEP：輪だけにして、普通の関数をはさまない
import sys,os,re,subprocess,hashlib
def close(t,i,a,b):
    n=0
    while i<len(t):
        if t[i]==a: n+=1
        elif t[i]==b:
            n-=1
            if n==0: return i
        i+=1
    return -1
def split(p):
    o=[];n=0;c=''
    for ch in p:
        n+=ch in'<({'; n-=ch in'>)}'
        if ch==',' and n==0: o.append(c); c=''
        else: c+=ch
    return o+[c] if c.strip() else o
def wrap(t):
    out='';i=0;k=0
    for m in re.finditer(r'(export\(c(?:, *\w+)?\) +|extern\(c[^)]*\) +)?\bfn (\w+) *(<)?',t):
        if m.start()<i or m[1] or m[3] or m[2]=='main': continue
        a=t.index('(',m.end()-1); b=close(t,a,'(',')'); q=t.find('{',b)
        if b<0 or q<0: continue
        e=close(t,q,'{','}'); ps=split(t[a+1:b]); r=t[b+1:q].strip()
        if e<0 or not all(':' in p for p in ps) or not r.startswith('->'): continue
        names=[p.split(':')[0].strip() for p in ps]; f=m[2]; P=', '.join(p.strip() for p in ps); s=', ' if ps else ''
        deep=os.environ.get('RW_DEEP'); body=t[q+1:e]
        out+=t[i:m.start()]+f'fn {f}({P}) {r} {{ {f}__x({", ".join(names)}{s}usize(1)) }} fn {f}__x({P}{s}nn__x: usize) {r} {{ if (nn__x == usize(0)) {{ {body} }} else {{ {f}__x({", ".join(names)}{s}nn__x - usize(1)) }} }}'
        i=e+1; k+=1
    return out+t[i:],k
if __name__=='__main__':
    R=os.environ['RW_REAL']; L=os.environ['RW_LOG']; a=sys.argv[1:]; src=[x for x in a if x.endswith('.nl')]
    if not src: sys.exit(subprocess.run([R,*a]).returncode)
    t=open(src[0]).read(); w,k=wrap(t); p=src[0][:-3]+'__w.nl'; open(p,'w').write(w); q=subprocess.run([R,*[p if x==src[0] else x for x in a]],capture_output=True,text=True)
    if k and q.returncode==0:
        q0=subprocess.run([R,'--check',src[0]],capture_output=True,text=True)
        if q0.returncode: h=hashlib.sha1(t.encode()).hexdigest()[:12]; open(f'{L}/{h}.nl','w').write('// '+q0.stderr.split('\n')[0]+'\n'+t); open(f'{L}/{h}.w.nl','w').write(w)
    if 'Sanitizer' in q.stderr or 'runtime error' in q.stderr or q.returncode<0: open(L+'/CRASH','a').write(src[0]+' '+q.stderr[:300]+'\n')
    c=q.stderr[q.stderr.find('[')+1:q.stderr.find(']')] if q.returncode else '受理'; open(L+'/log','a').write(f'{k and 1} {c}\n')
    sys.stdout.write(q.stdout); sys.stderr.write(q.stderr); sys.exit(q.returncode)
