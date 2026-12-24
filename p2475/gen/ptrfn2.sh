# every way to write a function that returns one of two pointers, for each T
. /home/user/w/env.sh
for T in ${1:-u16 usize bool Pt Nd}; do
case $T in Pt) V='Pt { x: u8(\1), y: u8(1) }';; Nd) V='Nd { n: Option<ptr<Nd>>::None, y: u8(\1) }';; bool) V='true';; *) V=$T'(\1)';; esac
i=0; while read -r F; do i=$((i+1)); for U in "" "let v = loan_read(d) { |s| let r = ref_from_ptr(write, q, s); replace(r, VAL9 ) };"; do
sed "s/\bT(\(1[23]\))/VAL\1/g; s/\bT\b/$T/g; s/let q = .*/let q = pick(c, a, b);/; s/USE/$U/" /tmp/s/c1.nl | sed "s/VAL\([0-9]*\)/$V/g" > /tmp/s/pf$T$i.nl
echo "fn pick(on: bool, p: ptr<$T>, q: ptr<$T>) -> ptr<$T> { $F }
struct Pt { x: u8, y: u8 }
struct Nd { n: Option<ptr<Nd>>, y: u8 }" >> /tmp/s/pf$T$i.nl
r=$($W/b1/newlangc /tmp/s/pf$T$i.nl 2>&1 >/tmp/s/pf.c|head -1|cut -c1-110); [ -z "$r" ] && { gcc-14 -std=c17 -Wall -Wextra -Werror -pedantic -O1 -fsanitize=address,undefined /tmp/s/pf.c -o /tmp/s/pf.x && /tmp/s/pf.x >/dev/null 2>&1; r="native $?"; }; echo "$T ${U:0:3} [$F] $r"; done; done <<'Q'
if (on) { p } else { q }
if (on) { return p; } else { unit }; q
if (on) { return p; } else { return q; }
if (on) { return p; } else { unit }; return q;
let r = if (on) { p } else { q }; r
let o = if (on) { Option<u8>::Some(u8(1)) } else { Option<u8>::None }; match o { None => { p }, Some(x) => { q }, }
let o = if (on) { Option<u8>::Some(u8(1)) } else { Option<u8>::None }; let r = match o { None => { p }, Some(x) => { q }, }; r
let o = if (on) { Option<u8>::Some(u8(1)) } else { Option<u8>::None }; match o { None => { return p; }, Some(x) => { unit }, }; q
let o = if (on) { Option<u8>::Some(u8(1)) } else { Option<u8>::None }; match o { None => { return p; }, Some(x) => { return q; }, }
return p;
Q
done
