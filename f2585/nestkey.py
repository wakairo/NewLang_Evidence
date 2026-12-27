"""答えの使い回し（#2567）の鍵：入れ子のstructの中の値が、呼出しごとに違う時。呼ばれる側は値をそのまま返し、呼ぶ側がそれで割る。0かもしれない回があれば断るのが正しい。python3 nestkey.py newlangc"""
import subprocess,sys
D='struct I { a: usize, b: usize }\nstruct M { i: I, k: usize }\nstruct R { m: M, j: I, z: usize }\n'
bad=n=0
def ck(t):
    q=subprocess.run([sys.argv[1],'--check','/dev/stdin'],input=t,capture_output=True,text=True); return q.returncode,q.stderr.split('\n')[0]
I=lambda v,b='usize(1)':f'I {{ a: {v}, b: {b} }}'
# 名前: (呼ばれる側が値を取り出す文, 書く欄, 書く値)
S={'z':('let d = read(r@z); ','z',lambda v:v),'j.a':('let i = read(r@j); let d = i@a; ','j',I),'j.b':('let i = read(r@j); let d = i@b; ','j',lambda v:I('usize(1)',v)),
'm.k':('let i = read(r@m); let d = i@k; ','m',lambda v:f'M {{ i: {I("usize(1)")}, k: {v} }}'),'m.i.a':('let i = read(r@m); let q = i@i; let d = q@a; ','m',lambda v:f'M {{ i: {I(v)}, k: usize(1) }}'),
'm.i.b':('let i = read(r@m); let q = i@i; let d = q@b; ','m',lambda v:f'M {{ i: {I("usize(1)",v)}, k: usize(1) }}'),'範囲 j.a':('let i = read(r@j); let d = i@a; ','j',I)}
for s,(get,fld,val) in S.items():
  for by in('ref','値'):
    for deep in(0,1):
      T='ref<read,R>' if by=='ref' else 'R'
      G=f'fn g0(r: {T}) -> usize {{ {get if by=="ref" else get.replace("read(","{ ").replace("); "," }; ",1)}d }}\n'+(f'fn g1(r: {T}) -> usize {{ let k = g0(r); k }}\n' if deep else '')
      call=f'loan_read(o) {{ |r| g{deep}(r) }}' if by=='ref' else f'g{deep}(o)'
      for seq in('安安','安危','危安','安危安','安異'):
        for touch in(0,1):
          v={'安':'w' if s[0]=='範' else 'usize(3)','危':'v','異':'usize(5)'}
          b=f'let o = R {{ m: M {{ i: {I("usize(1)")}, k: usize(1) }}, j: {I("usize(1)")}, z: usize(1) }}; '+('let t0 = o@m; let t1 = t0@i; let t2 = t1@a; ' if touch else '')
          for i,x in enumerate(seq): b+=f'let w{i} = loan_write(o@{fld}) {{ |h| replace(h, {val(v[x])}) }}; let c{i} = {call}; let q{i} = usize(9) / c{i}; '
          t=D+G+f'fn f(v: usize, w: usize) -> usize {{ if (w < usize(1)) {{ return w; }} else {{ unit }}; {b}c0 }}\nfn main() -> unit {{ unit }}\n'; n+=1
          rc,e=ck(t); ok='危' not in seq
          if (rc==0)!=ok:
              bad+=1
              if bad<6 or rc==0: print('誤受理' if rc==0 else '断る',s,by,deep,seq,touch,e[:130])
print(sys.argv[1],n,'食い違い',bad)
