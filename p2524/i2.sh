N=$1; n=0
P='struct Ct { freq: u16, len: u16 } '
C='Ct { freq: u16(1), len: u16(2) }'
A='let a = Array<Ct,3>{Ct { freq: u16(1), len: u16(2) }, Ct { freq: u16(3), len: u16(4) }, Ct { freq: u16(5), len: u16(6) }};'
K(){ local d=$1; for i in 0 1 2; do echo "let v$i = loan_read(a) { |r| read(element(array_span(r), usize($i))) }; assert(v$i@freq == u16(${d:$((2*i)):1})); assert(v$i@len == u16(${d:$((2*i+1)):1}));"; done; }
while IFS='|' read -r w body; do body=${body//CC/$C}; echo "$P fn bump2(b: span<write,Ct>) -> unit { if (usize(0) < len(b)) { store(element(b, usize(0)), $C) } else { unit } } fn bump(ba: ref<write,Array<Ct,3>>, at: usize) -> unit { let b = array_span(ba); let n = len(b); assert(n == usize(3)); assert(at < n); $body } fn main() -> unit { $A loan_write(a) { |r| bump(r, usize(1)) }; $(K $w) unit }" > q.nl
$N q.nl >q.c 2>e; r=$?; [ $r = 0 ] && { gcc-14 -std=c17 -O2 -Wall -Wextra -Werror -fsanitize=address,undefined q.c -o q 2>&1 | head -3; ./q 2>&1 | head -2; r="run ${PIPESTATUS[0]}"; }; echo "$r $(cut -c1-140 e) :: $body"; done <<'T'
121256|store(element(b, at), CC); store(element(b, usize(2)), Ct { freq: u16(5), len: u16(6) })
123412|store(element(b, usize(2)), CC)
341212|let o = replace(element(b, usize(2)), CC); store(element(b, usize(0)), Ct { freq: u16(3), len: if (o@len == u16(6)) { u16(4) } else { u16(0) } }); store(element(b, at), CC)
563456|store(element(b, usize(0)), read(element(b, usize(2))))
341256|swap(element(b, usize(0)), element(b, at))
563412|swap(element(b, usize(0)), element(b, usize(2)))
121212|bump2(b); store(element(b, at), CC); store(element(b, usize(2)), CC)
T
