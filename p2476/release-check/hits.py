import subprocess,re,sys
old,new='/tmp/oldnl','/tmp/b/newlangc'
fs=subprocess.run(['git','ls-files','*.nl'],capture_output=True,text=True).stdout.split()
H='struct Zed{next:Option<ptr<Zed>>,payload:u8}\nfn zed()->unit{let zt=Zed{next:Option<ptr<Zed>>::None,payload:u8(2)};let zp=loan_read(zt){|r|ptr_from_ref(r)};let zh=Zed{next:Option<ptr<Zed>>::None,payload:u8(1)};zh@payload;unit}\n'
from collections import Counter
c=Counter();h=[]
R=lambda *a:subprocess.run(a,capture_output=True,text=True)
for f in fs:
    p=R(new,f)
    if p.returncode==4:
        s=re.sub(r'(fn main\(\)\s*->\s*unit\s*\{)',r'\1 zed();',H+open(f).read(),count=1)
        open('/tmp/z.nl','w').write(s)
        q=[R(b,'/tmp/z.nl') for b in(old,new)];k=R(new,'--check','/tmp/z.nl').returncode
        c[k,q[0].returncode,q[1].returncode]+=1
        if q[0].returncode!=q[1].returncode: h.append((f,len(open(f).read())))
print(c);print(h)
