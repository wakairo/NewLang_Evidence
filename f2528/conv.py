# 整数の変換の前提を、値どうしの関係をつないで示す形（#2524 の j）。鎖の長さ 1〜3、上限ちょうどと1つ上、切れた鎖、向きの逆。
import subprocess,sys
MAX={'u8':2**8-1,'u16':2**16-1,'u32':2**32-1}
J=[]
for ty,X in MAX.items():
  for lim in(X-1,X,X+1,X+2):
    for last in('<','<='):
      for links in(('<=',),('<=','<='),('<','<='),('<','<'),('>=','<='),('cut','<='),('==','<='),('!=','<=')):
        for way in('return','arm','assert'):
            n=len(links); vs=[f'v{i}' for i in range(n+1)]; F=[(vs[i],o,vs[i+1]) for i,o in enumerate(links) if o!='cut']+[(vs[n],last,f'usize({lim})')]
            g=lambda c:{'return':f'if ({c}) {{ unit }} else {{ return {ty}(0); }}; ','assert':f'assert({c}); ','arm':f'if ({c}) {{ '}[way]
            b=''.join(g(' '.join(f)) for f in F)+f'{ty}(v0)'+(f' }} else {{ {ty}(0) }}'*len(F) if way=='arm' else '')
            top=lim-(last=='<')-sum(o=='<' for o in links); ok=top<=X and not {'>=','cut','!='}&set(links)
            J.append((f'{ty}/{lim-X:+d}{last}/{links}/{way}',ok,f'fn f({", ".join(v+": usize" for v in vs)}) -> {ty} {{ {b} }}\nfn main() -> unit {{ let r = f({", ".join("usize(0)" for _ in vs)}); unit }}\n'))
print(len(J),'safe',sum(j[1] for j in J))
for K in sys.argv[1:]:
    a=[0,0]
    for n,ok,s in J:
        r=not subprocess.run([K,'--check','/dev/stdin'],input=s,capture_output=True,text=True).returncode; a[ok]+=r
        if r and not ok: print('!!!',n)
    print(K,'accepted unsafe, safe',a)
