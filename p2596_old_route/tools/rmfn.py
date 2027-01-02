"""rmfn.py NAME... : delete these functions (definition and prototypes) in src/ and include/"""
import sys,glob,re; sys.path.insert(0,'/tmp/o'); import pe
fs=[pe.F(p) for p in glob.glob('src/*.[ch]')+glob.glob('include/newlang/*.h')]
for nm in sys.argv[1:]:
    n=0
    for f in fs:
        i=0
        while i<len(f.t):
            if f.t[i]==nm and f.t[i+1]=='(':
                j=f.match(i+1)
                if f.t[j+1] in(';','{'):
                    d=0;k=i
                    a=f.left(i-1,{';','}','{'})+1
                    if f.t[a] in('return','if') or '=' in f.t[a:i] or '(' in f.t[a:i]: i+=1; continue
                    # a directive between: keep it
                    e=j+2 if f.t[j+1]==';' else f.match(j+1)+1
                    w=f.w[a]; h=w.rfind('\n#'); keep=w[:w.find('\n',h+1)+1] if '#' in w else ''
                    w2=f.w[e]; f.cut(a,e,False); f.w[a]=(keep.rstrip('\n')+w2) if keep else w2; n+=1; i=a; continue
            i+=1
    print(nm,n)
for f in fs:
    if f.text()!=f.orig: open(f.p,'w').write(f.text())
