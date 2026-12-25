# 整数の3つ（<<、ビット演算、同じ幅の uN と mN）の固定した対。未実装。答えは全部の u8 の値で決める。
# python3 ints.py [newlangc]   長さ8の範囲を、計算した値で読む。危険なのに受理なら !!!。
import subprocess,sys
B=lambda x:x&255
# name: (statements giving `i: u8`, the same in Python over a, b)
C={
'and':('let i = a & u8(7);',lambda a,b:a&7),'and-8':('let i = a & u8(8);',lambda a,b:a&8),'and-left':('let i = u8(7) & a;',lambda a,b:7&a),
'or':('let x = a & u8(5); let y = b & u8(6); let i = x | y;',lambda a,b:a&5|b&6),'or-over':('let x = a & u8(6); let y = b & u8(9); let i = x | y;',lambda a,b:a&6|b&9),
'xor-over':('let x = a & u8(8); let y = b & u8(7); let i = x ^ y;',lambda a,b:a&8^b&7),'not':('let i = ~a;',lambda a,b:B(~a)),'not-and':('let x = ~a; let i = x & u8(7);',lambda a,b:~a&7),'not-top':('let x = a | u8(248); let i = ~x;',lambda a,b:B(~(a|248))),
'shl-lost':('let x = a << usize(5); let i = x >> usize(5);',lambda a,b:B(a<<5)>>5),'shl-over':('let x = a & u8(3); let i = x << usize(2);',lambda a,b:(a&3)<<2),'shl':('let x = a & u8(1); let i = x << usize(2);',lambda a,b:(a&1)<<2),
'shl-monotone':('if (a <= u8(7)) { unit } else { return u8(0); }; let x = u8(128) | a; let y = x << usize(1); let i = y >> usize(1);',lambda a,b:None if a>7 else B((128|a)<<1)>>1),
'shl-relation':('let y = b << usize(1); if (y <= u8(7)) { unit } else { return u8(0); }; let i = b;',lambda a,b:None if B(b<<1)>7 else b),
'wrap-add':('if (a <= u8(7)) { unit } else { return u8(0); }; let x = m8(a) + m8(1); let i = u8(x);',lambda a,b:None if a>7 else B(a+1)),
'wrap-sub':('if (a <= u8(7)) { unit } else { return u8(0); }; let x = m8(a) - m8(1); let i = u8(x);',lambda a,b:None if a>7 else B(a-1)),
'wrap-below':('let x = m8(a) + m8(b); let y = u8(x); if (y <= u8(7)) { unit } else { return u8(0); }; let i = a;',lambda a,b:None if B(a+b)>7 else a),
'wrap-mul':('if (a <= u8(7)) { unit } else { return u8(0); }; let x = m8(a) * m8(b); let i = u8(x);',lambda a,b:None if a>7 else B(a*b)),
'wrap-equal':('let x = m8(a) + m8(1); if (x == m8(0)) { unit } else { return u8(0); }; let i = a;',lambda a,b:None if B(a+1) else a),
'equal':('let x = m8(a); if (x == m8(3)) { unit } else { return u8(0); }; let i = u8(x);',lambda a,b:None if a!=3 else a),
'there-and-back':('if (a <= u8(7)) { unit } else { return u8(0); }; let x = m8(a); let i = u8(x);',lambda a,b:None if a>7 else a),
'constant-wrap':('let x = m8(250) + m8(9); let i = u8(x);',lambda a,b:3),'constant-under':('let x = m8(1) - m8(2); let i = u8(x);',lambda a,b:255),
}
for n,(s,f) in C.items():
    v=[(a,b) for a in range(256) for b in range(256) if (f(a,b) or 0)>7]; bad=bool(v)
    t=f'fn f(s: span<read,u8>, a: u8, b: u8) -> u8 {{ if (len(s) == usize(8)) {{ {s} read(element(s, usize(i))) }} else {{ u8(0) }} }}\nfn main() -> unit {{ unit }}\n'
    r=[]
    for K in sys.argv[1:]:
        q=subprocess.run([K,'--check','/dev/stdin'],input=t,capture_output=True,text=True); r.append('OK' if not q.returncode else q.stderr[q.stderr.find('['):q.stderr.find(']')+1])
    print('!!!' if bad and 'OK' in r else '   ',n,'bad' if bad else 'ok',v[:1],r)
