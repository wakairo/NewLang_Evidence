# 剰余で範囲に戻す値を運ぶ、広い型の形（独立原本C04）。a と b の最大は M-1（初期値も見る）と式で分かるので、答えは計算で決める。
import subprocess,sys
MAX={'u16':2**16-1,'u32':2**32-1,'u64':2**64-1,'usize':2**64-1}
def t(ty,M,C,a0,mode): # mode: how b is reduced
    red={'rem':f'b_sum % {ty}({M})','none':'b_sum','one-arm':f'if (x == {ty}(0)) {{ b_sum }} else {{ b_sum % {ty}({M}) }}'}[mode]
    return f'fn f(data: span<read,u8>, n: {ty}) -> {ty} {{ loop (i = usize(0), a = {a0}, b = {ty}(0)) {{ if (i < len(data)) {{ let x = {ty}(read(element(data, i))); let a_sum = a + x; let a_next = a_sum % {ty}({M}); let b_sum = b + a_next; let b_next = {red}; continue(i + usize(1), a_next, b_next); }} else {{ let high = b * {ty}({C}); return high + a; }} }} }}\nfn main() -> unit {{ unit }}\n'
J=[]
for ty,X in MAX.items():
    for M in (2,251,255,256,65521,65535,65536,65537,2**31,2**31+1,2**32-256,2**32-255,2**32-1,2**63,2**63+1,2**64-256,2**64-255):
        if M>X: continue
        top=(X-(M-1))//(M-1)
        for C in {1,65536,top,top+1}:
            if C>X: continue
            for a0 in (f'{ty}(1)',f'{ty}({X-255})',f'{ty}({X-254})','n'):
                for m in('rem','none','one-arm'):
                    A={'n':X,f'{ty}(1)':1}.get(a0) or int(a0[len(ty)+1:-1]); hiA=max(A,M-1)
                    ok=m=='rem' and hiA+255<=X and (M-1)+(M-1)<=X and (M-1)*C+(M-1)<=X   # 最初の a が大きいのは b が0の時だけ
                    J.append((f'{ty}/{M}/{C}/{a0}/{m}',ok,t(ty,M,C,a0,m)))
print(len(J),'safe',sum(j[1] for j in J))
for K in sys.argv[1:]:
    a=[0,0]
    for n,ok,s in J:
        r=not subprocess.run([K,'--check','/dev/stdin'],input=s,capture_output=True,text=True).returncode
        a[ok]+=r
        if r and not ok: print('!!!',n)
    print(K,'accepted unsafe, safe',a)
