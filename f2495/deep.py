# 関数が段々に呼び合う形の、時間と答え。全部の段が自分の選択を片付ける。
import sys,time; import pth; from pth import *
for c in sys.argv[1:]:
    for d in (4,7,8,9,10,12,20,40):
        fs=FN+f"fn dp0({SG}) -> unit {{ whole(on, p, q, s) }}\n"
        for l in range(1,d+1): fs+=f"fn dp{l}({SG}) -> unit {{ whole(on, p, q, s); dp{l-1}(on, p, q, s); whole(on, p, q, s) }}\n"
        src=prog(fs,call(f'dp{d}')+';\n'+W2+T2.replace(EN,end('c')+EN),'abc'); p=f'/tmp/w/r/deep.nl'; open(p,'w').write(src)
        t=time.time(); r=run([c,'--check',p],timeout=40); print(c.split('/')[2],d,r.returncode,(re.search(r'\[([\w-]+)\]',r.stderr) or [0,r.stderr[:50]])[1],round(time.time()-t,2),flush=True)
