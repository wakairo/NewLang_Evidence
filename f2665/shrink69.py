import sys,re; sys.path.insert(0,'/home/user/NewLang_Evidence/f2665'); S=sys.argv[1:]; sys.argv=['x']; import wide69 as w,run
# 波かっこの塊を、中の部分式や u8(1) に置き換えて縮める
def blocks(t,a):
    st=[];o=[]
    for i in range(a,len(t)):
        if t[i]=='{': st.append(i)
        elif t[i]=='}' and st: o.append((st.pop(),i))
    return o
def shrink(t,bad):
    a=t.index('export(c)'); go=True
    while go:
        go=False
        # 文を消す
        for m in sorted(re.finditer(r'let \w+ = [^;{}]*; ',t[a:]),key=lambda m:-len(m[0])):
            u=t[:a+m.start()]+t[a+m.end():]
            if bad(u): t=u; go=True; break
        if go: continue
        B=sorted(blocks(t,a),key=lambda b:b[0]-b[1])
        for i,j in B:
            for p,q in [b for b in B if i<b[0] and b[1]<j][:12]:
                u=t[:i]+t[p:q+1]+t[j+1:]
                if bad(u): t=u; go=True; break
            if go: break
        if go: continue
        for i,j in B:
            for r in('{ u8(1) }','{ let o = shut(a); u8(1) }','{ Cabinet::Vacant }'):
                if len(r)<j-i:
                    u=t[:i]+r+t[j+1:]
                    if bad(u): t=u; go=True; break
            if go: break
    return t
if __name__=='__main__':
    import subprocess,tempfile,os
    def q(k,t):
        with tempfile.TemporaryDirectory() as d:
            open(d+'/x.nl','w').write(t); a=subprocess.run([k,'--check',d+'/x.nl'],capture_output=True).returncode
            return a,subprocess.run([k,'--emit-c-library',d+'/o',d+'/x.nl'],capture_output=True).returncode
    import os; P=os.environ.get('CAND','/tmp/c/n69-b/newlangc'); M=os.environ.get('BASE','/tmp/c/p73-b/newlangc')
    for s in S:
        mode,s=s.split(':'); t=w.prog(int(s),False)[0]
        bad={'cmis':lambda u:q(P,u)==(0,4),'cnew':lambda u:q(P,u)==(0,4) and q(M,u)!=(0,4),'lost':lambda u:q(M,u)==(0,0) and q(P,u)[0]==3}[mode]
        if not bad(t): print(s,'印と違う'); continue
        u=shrink(t,bad); print('==',mode,s,q(M,u),q(P,u)); print(u[u.index('export(c)'):].split('\n')[0])
