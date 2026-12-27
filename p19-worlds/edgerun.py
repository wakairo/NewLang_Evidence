import subprocess,os,tempfile
s=open('edge.py').read().split('import tempfile')[0].replace('O,N=sys.argv[1:3]','')
g={}; exec(s,g)
AT=dict(relation=338,bounded=336,ref=305,known=339,option=336,later=334,calls=58,values=250)
for n,f in g['T'].items():
  for k in (AT[n]-1,AT[n],AT[n]+7):
    s=g['LIB']+f(k,0)+"\nfn main() -> unit { unit }\n"; has='a: usize' in f(0,0).split(')')[1]
    outs=[]; text=[]
    for x in ('nl_m','nl_d'):
      with tempfile.TemporaryDirectory() as d:
        open(d+'/a.nl','w').write(s); subprocess.run([os.path.abspath(x),'--emit-c-library','o','a.nl'],cwd=d,check=True)
        h=open(d+'/o.h').read(); a3='size_t' in h.split('go(')[1].split(')')[0].split('v')[-1] or h.split('go(')[1].split(')')[0].count(',')==3
        r='(int)' if not 'void go' in h.replace('  ',' ') else ''
        call=f"go(p,n,v{',a' if a3 else ''})"
        open(d+'/m.c','w').write('#include "o.h"\n#include <stdio.h>\n#include <stdlib.h>\nint main(void){for(size_t n=0;n<80;n=n<12?n+1:n+17)for(size_t a=0;a<12;++a)for(int v=0;v<3;++v){uint8_t*p=malloc(n+1);for(size_t i=0;i<n;++i)p[i]=9;'+(f'printf("%d ",{r}{call});' if r else call+';')+'for(size_t i=0;i<n;++i)printf("%d",p[i]);puts("");free(p);}}')
        subprocess.run(['gcc-14','-fsanitize=address,undefined','-fno-sanitize-recover','-w','o.c','m.c','-o','t'],cwd=d,check=True)
        q=subprocess.run([d+'/t'],capture_output=True,text=True); outs.append((q.returncode,q.stdout)); text.append(open(d+'/o.c').read().split('\n',12)[-1])
    print(n,k,outs[0]==outs[1],outs[0][0],len(outs[0][1]),'C',text[0]==text[1],flush=True)
