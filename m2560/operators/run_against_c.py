import sys,re,subprocess,os,tempfile,random
sys.argv=['t','/tmp/b0/newlangc']; exec(open('/tmp/t.py').read().split("if __name__")[0])
n=0;bad=0
for e,t,need,same in R:
    if need==9: continue
    ce=re.sub(r'usize\((\d+)\)',r'(size_t)\1',e).replace('len(s)','n')
    src=H+t+' { '+G+'let n = len(s); assert(n <= usize(9)); '+e.replace('len(s)','n')+' }\n'
    with tempfile.TemporaryDirectory() as d:
        open(d+'/x.nl','w').write(src)
        for l in range(need,4):
            q=subprocess.run(['/tmp/b0/newlangc','--emit-c-library',d+'/o',d+'/x.nl'],capture_output=True,text=True,env={**os.environ,'OPS':str(l)}); assert q.returncode==0,(e,l,q)
            if l==need:
                open(d+'/m.c','w').write('#include "o.h"\n#include <stdio.h>\n#include <stdbool.h>\nint main(void){unsigned long k=0;static const unsigned char s[9];for(size_t a=0;a<10;a+=1)for(size_t b=0;b<10;b++)for(size_t c=1;c<10;c++)for(size_t d=0;d<10;d+=3)for(int z=0;z<8;z++)for(size_t n=0;n<10;n+=3){bool p=z&1,q=z&2,r=z&4;(void)r;k++;if(f(a,b,c,d,s,n,p,q,r)!=('+ce+')){printf("NG");return 1;}}printf("%lu",k);}')
                g=subprocess.run(['gcc-14','-std=gnu17','-I'+d,d+'/m.c',d+'/o.c','-o',d+'/m'],capture_output=True,text=True)
                if g.returncode: print(g.stderr[:500]); 
                r=subprocess.run([d+'/m'],capture_output=True,text=True).stdout; ref=open(d+'/o.c').read(); print(e,r); n+=1; bad+=r=='NG' or not r
            else: bad+=open(d+'/o.c').read()!=ref
print(n,'bad',bad)
