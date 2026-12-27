"""need.py LEVEL FILE...: which functions still need their body, one failure at a time."""
import sys,re,subprocess,os
def run(p,l,full):
    e=dict(os.environ,NL_SUM=l,NL_ONE=','.join(f+'=FF' for f in full))
    try:a=subprocess.run(['/tmp/m/sS','--check',p],capture_output=True,text=True,env=e,timeout=200)
    except subprocess.TimeoutExpired:return 1,'TIME'
    return a.returncode,a.stderr.split('\n')[0].replace(p,'')
def need(p,l):
    src=open(p).read();names=re.findall(r'^(?:export\(c\) )?fn (\w+)',src,re.M)
    full=[];rc,err=run(p,l,full);why=[]
    while rc:
        m=re.match(r':(\d+)',err);ln=int(m.group(1)) if m else 0
        lines=src.split('\n')
        # the function that holds the line, and its callees first
        st=max([i for i in range(ln) if re.match(r'(export\(c\) )?fn ',lines[i])] or [0]);en=next((i for i in range(st+1,len(lines)) if re.match(r'(export\(c\) )?fn ',lines[i])),len(lines))
        body='\n'.join(lines[st:en]);first=[n for n in names if n not in full and re.search(r'\b'+n+r'\(',body)]
        for f in first+[n for n in names if n not in full and n not in first]:
            r2,e2=run(p,l,full+[f])
            if r2==0 or e2!=err:break
        else:return full,why,err
        full.append(f);why.append((f,err[:110]));rc,err=r2,e2
    return full,why,''
if __name__=='__main__':
    for p in sys.argv[2:]:
        f,w,e=need(p,sys.argv[1]);print(p.split('/')[-1],sys.argv[1],'needs',f,'stuck:'+e if e else 'ok');[print('   ',x) for x in w]
