import subprocess,sys
K=sys.argv[1:]
H='fn f(d: span<write,u8>, s: span<read,u8>, n: usize) -> usize { %s }\n'
M='''fn main() -> unit { let a = Array<u8,4>{u8(0),u8(0),u8(0),u8(0)}; let b = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)};
 let r = loan_write(a) { |x| loan_read(b) { |y| f(array_span(x), array_span(y), usize(4)) } }; assert(r == usize(%d)); let z = loan_read(a) { |x| read(element(array_span(x), usize(3))) }; assert(z == u8(%d)); unit }
'''
G='if (n > len(d)) { return usize(0); } else { unit }; if (n > len(s)) { return usize(0); } else { unit }; '
two='loop (p = usize(0), a = n, b = n) { if (a > usize(0)) { copy_elements(subspan(d, usize(0), a), subspan(s, usize(0), b)); continue(p + usize(1), a - usize(1), b - usize(1)); } else { break p; } }'
chunk='loop (p = usize(0)) { let left = %s - p; if (left == usize(0)) { break p; } else { unit }; let k = if (left < usize(3)) { left } else { usize(3) }; copy_elements(subspan(d, p, k), subspan(s, p, k)); continue(p + k); }'
T=[('two ok',G+two,1,4,4),('two bad step',G+two.replace('b - usize(1)','b'),0,0,0),('two bad noguard',G.split('; if')[0]+'; '+two,0,0,0),
('chunk ok',G+chunk%'n',1,4,4),('chunk bad len',G+(chunk%'n').replace('subspan(s, p, k)','subspan(s, p, left)'),0,0,0),
('chunk bad guard',G.split('; if')[0]+'; '+chunk%'n',0,0,0),
('result ok',G+'let k = loop (i = usize(0), m = n) { if (i < usize(2)) { continue(i + usize(1), m); } else { break m; } }; copy_elements(subspan(d, usize(0), k), subspan(s, usize(0), n)); k',0,4,4),
('result len ok',G+'let k = loop (i = usize(0), m = n) { if (i < usize(2)) { continue(i + usize(1), m); } else { break m; } }; copy_elements(subspan(d, usize(0), k), subspan(s, usize(0), k)); k',1,4,4)]
for n,b,ok,r,z in T:
    for k in K:
        o=[]
        for t in(H%b+'fn main() -> unit { unit }\n',H%b+M%(r,z)):
            q=subprocess.run([k,'/dev/stdin'],input=t,capture_output=True,text=True); e=q.stderr
            if q.returncode==0 and 'f(' in t and 'assert' in t:
                open('/tmp/ix.c','w').write(q.stdout); g=subprocess.run('gcc-14 -std=c17 -fsanitize=address,undefined -fno-sanitize-recover /tmp/ix.c -o /tmp/ix && /tmp/ix',shell=True,capture_output=True,text=True); e='RUN%d'%g.returncode+g.stderr[-300:]; o.append(e)
            else: o.append('OK' if q.returncode==0 else e[e.find('['):e.find(']')+1])
        print(n,ok,o)
