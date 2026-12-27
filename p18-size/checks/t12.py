exec(open('/tmp/p18/t8.py').read().split("for n,(D,g,b)")[0])
H=lambda t:'fn h(x: %s, m: usize) -> %s { '%(t,t)+''.join(f'if (m == usize({i})) {{ return x; }} else {{ unit }}; ' for i in range(20))+'x }'
A={
'lower':(H('usize'),'if (usize(5) <= n && n < usize(30)) { let r = h(n, m); let q = r - usize(5); unit } else { unit };','if (usize(2) <= n && n < usize(30)) { let r = h(n, m); let q = r - usize(5); unit } else { unit };'),
'upper':(H('usize'),'if (n < usize(3)) { let r = h(n, m);'+IX+' unit } else { unit };','if (n < usize(30)) { let r = h(n, m);'+IX+' unit } else { unit };'),
'zero':(H('i32').replace('i32(63)','i32(63)'),'let k = i32(n % usize(9)) - i32(4); if (k != i32(0)) { let r = h(k, m); let q = i32(9) / r; unit } else { unit };','let k = i32(n % usize(9)) - i32(4); let r = h(k, m); let q = i32(9) / r;'),
'ones':(H('i32'),'let k = i32(n % usize(9)) - i32(4); if (k != i32(0)) { if (k != i32(0) - i32(1)) { let r = h(k, m); let q = i32(-2147483648) / r; unit } else { unit } } else { unit };','let k = i32(n % usize(9)) - i32(4); if (k != i32(0)) { let r = h(k, m); let q = i32(-2147483648) / r; unit } else { unit };'),
}
if __name__=='__main__':
  for n,(D,g,b) in A.items():
    b0=[run('/tmp/p18/nloff',f(P(D,g),*q)) for q in Q(g,b)]
    print(n,[x[0] for x in b0],b0[0][1][11:120],'|',b0[1][1][11:120],[i for i in range(1,51) if any(subprocess.run(['/tmp/p18/nl_m3','--check','/dev/stdin'],input=f(P(D,g),*q),capture_output=True,text=True,env={**os.environ,'XF':str(i)}).returncode==0 for q in Q(g,b)[1:])])
