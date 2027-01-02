import subprocess,sys,re
src,out,ok,bad,code=sys.argv[1:6]
def t(s):
    open('/tmp/v36/red.nl','w').write(s)
    a=subprocess.run([ok,'--check','/tmp/v36/red.nl'],capture_output=True,text=True)
    if a.returncode: return False
    b=subprocess.run([bad,'--check','/tmp/v36/red.nl'],capture_output=True,text=True)
    return b.returncode!=0 and code in b.stderr
s=open(src).read(); assert t(s)
ch=True
while ch:
    ch=False
    i=0
    while i<len(s):
        cands=[]
        if s[i]=='{':
            d=0
            for j in range(i,len(s)):
                d+=(s[j]=='{')-(s[j]=='}')
                if d==0: break
            e=j+1
            cands=[s[:i]+'{ unit }'+s[e:], s[:i]+s[e+1:] if s[e:e+1]==';' else None, s[:i]+s[i+1:j]+s[e:]]
            if s[e:e+1]==';': cands.append(s[:i]+s[i+1:j].replace(' unit','')+s[e+1:])
        elif i==0 or s[i-1] in ' \n':
            # remove statement up to matching ;
            d=0
            for j in range(i,len(s)):
                d+=(s[j] in '{(')-(s[j] in '})')
                if d<0: break
                if d==0 and s[j]==';': cands=[s[:i]+s[j+1:]]; break
        if s[i]=='\n':
            j=s.find('\n',i+1)
            if j>0: cands.append(s[:i]+s[j:])
        for c in cands:
            if c and len(c)<len(s) and t(c): s=c; ch=True; break
        else: i+=1
open(out,'w').write(s); print(s)
