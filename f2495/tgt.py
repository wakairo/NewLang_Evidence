# 差分から狙った形。bad は範囲外か寿命の誤り、ok は対。
from lib import *
A4="Array<u8,4>{u8(1), u8(2), u8(3), u8(4)}"; R=lambda k:f"loan_read(a) {{ |r| read(element(array_span(r), {k})) }}"
def f(body,calls,pre=''): return pre+f"fn f(i: usize, j: usize, on: bool) -> u8 {{ let a = {A4}; {body} }}\nfn main() -> unit {{ {calls} unit }}\n"
C={}
def pair(n,b,o,bc,oc=None,pre=''): C[n+'/bad']=f(b,bc,pre); C[n+'/ok']=f(o,oc or bc,pre)
c=lambda *a:'let r%d = f(usize(%d), usize(%d), %s); '%(sum(a[:2])%97,*a)
# 呼出しごとの値が腕と矛盾する時に、別の呼出しの分まで受理しないか
pair('two-calls-arm',"if (i < usize(9)) { "+R('i')+" } else { u8(0) }","if (i < usize(4)) { "+R('i')+" } else { u8(0) }",c(50,0,'true')+c(7,0,'true'))
pair('unentered-sub',"if (i <= j) { let d = j - i; loan_read(a) { |r| let t = subspan(array_span(r), i, d); if (usize(0) < len(t)) { read(element(t, usize(0))) } else { u8(0) } } } else { u8(0) }","if (i <= j && j <= usize(4)) { let d = j - i; loan_read(a) { |r| let t = subspan(array_span(r), i, d); if (usize(0) < len(t)) { read(element(t, usize(0))) } else { u8(0) } } } else { u8(0) }",c(5,1,'true')+c(1,9,'true'))
pair('unentered-start',"if (j < i) { u8(0) } else { loan_read(a) { |r| let t = subspan(array_span(r), i, usize(1)); read(element(t, usize(0))) } }","if (i < usize(4)) { loan_read(a) { |r| let t = subspan(array_span(r), i, usize(1)); read(element(t, usize(0))) } } else { u8(0) }",c(5,1,'true')+c(9,9,'true'))
# 開いた span の長さを、確保した上限と取り違えないか
pair('open-len',"if (i <= usize(4)) { loan_read(a) { |r| let t = subspan(array_span(r), usize(0), i); read(element(t, usize(0))) } } else { u8(0) }","if (i <= usize(4) && usize(0) < i) { loan_read(a) { |r| let t = subspan(array_span(r), usize(0), i); read(element(t, usize(0))) } } else { u8(0) }",c(0,0,'true'),c(1,0,'true'))
pair('open-const-sub',"if (i <= usize(4)) { loan_read(a) { |r| let t = subspan(array_span(r), usize(0), i); let u = subspan(t, usize(0), usize(2)); read(element(u, usize(1))) } } else { u8(0) }","if (i <= usize(4) && usize(2) <= i) { loan_read(a) { |r| let t = subspan(array_span(r), usize(0), i); let u = subspan(t, usize(0), usize(2)); read(element(u, usize(1))) } } else { u8(0) }",c(1,0,'true'),c(3,0,'true'))
pair('open-choose',"if (i <= usize(4) && j <= usize(4)) { loan_read(a) { |r| let s = subspan(array_span(r), usize(0), i); let t = subspan(array_span(r), usize(0), j); if (usize(2) < len(s)) { read(element(t, usize(2))) } else { u8(0) } } } else { u8(0) }","if (i <= usize(4) && j <= usize(4)) { loan_read(a) { |r| let s = subspan(array_span(r), usize(0), i); let t = subspan(array_span(r), usize(0), j); if (usize(2) < len(s)) { read(element(s, usize(2))) } else { u8(0) } } } else { u8(0) }",c(4,1,'true'))
# 開いた span 越しの書込みで、どの要素の事実も残さない
AR="let ix = Array<usize,3>{usize(0), usize(1), usize(2)}; "
pair('open-write',AR+"if (i <= usize(2)) { loan_write(ix) { |r| let t = subspan(array_span(r), i, usize(1)); store(element(t, usize(0)), j) }; let k = loan_read(ix) { |r| read(element(array_span(r), usize(1))) }; "+R('k')+" } else { u8(0) }",AR+"if (i <= usize(2)) { loan_write(ix) { |r| let t = subspan(array_span(r), i, usize(1)); store(element(t, usize(0)), j) }; let k = loan_read(ix) { |r| read(element(array_span(r), usize(1))) }; if (k < usize(4)) { "+R('k')+" } else { u8(0) } } else { u8(0) }",c(1,99,'true'))
# 関数の中の確認が、戻り値に付いて別の実引数へ移らないか
P="fn ck(v: usize, w: usize) -> usize { if (v < usize(4)) { v } else { usize(0) } }\nfn sec(v: usize, w: usize) -> usize { if (v < usize(4)) { w } else { usize(0) } }\nfn lt(v: usize, w: usize) -> bool { v < w }\nfn both(v: usize, w: usize) -> bool { if (v < usize(4)) { return true; } else { unit }; w < usize(4) }\n"
pair('result-of-other',"let k = sec(i, j); "+R('k'),"let k = ck(i, j); "+R('k'),c(1,9,'true'),pre=P)
pair('bool-swap',"let b = lt(j, i); if (b && i <= usize(4)) { "+R('i')+" } else { u8(0) }","let b = lt(i, j); if (b && j <= usize(4)) { "+R('i')+" } else { u8(0) }",c(4,0,'true'),c(1,3,'true'),pre=P)
pair('bool-early',"let b = both(i, j); if (b) { "+R('j')+" } else { u8(0) }","let b = both(i, i); if (b) { "+R('i')+" } else { u8(0) }",c(1,9,'true'),pre=P)
pair('two-results',"let p = lt(i, usize(4)); let q = lt(j, usize(4)); if (q) { "+R('i')+" } else { u8(0) }","let p = lt(i, usize(4)); let q = lt(j, usize(4)); if (p) { "+R('i')+" } else { u8(0) }",c(9,1,'true'),pre=P)
# heap の配列
HP="let g = match try_allocate_one<Array<u8,4>>() { None => { return unit; }, Some(g) => { g }, }; let OneBacking { allocation, raw } = g; let sl = into_slot<Array<u8,4>>(raw); let life = lifetime_domain(); let p = loan_read(life) { |s| initialize(sl, %s, s) };"%A4
END="let e = loan_exclusive_read(life) { |x| destroy(p, x) }; "; FIN="deallocate(allocation, erase_slot<Array<u8,4>>(e)); finalize_domain(life);"
RD="let v = loan_read(life) { |s| let r = ref_from_ptr(read, p, s); read(element(array_span(r), usize(%d))) }; "
hp=lambda b:"fn main() -> unit { "+HP+b+" unit }\n"
C['heap/ok']=hp(RD%3+END+FIN); C['heap-stale/bad']=hp(END+RD%3+FIN); C['heap-oob/bad']=hp(RD%4+END+FIN); C['heap-freed/bad']=hp(END+"deallocate(allocation, erase_slot<Array<u8,4>>(e)); "+RD%1+"finalize_domain(life);")
C['heap-escape/bad']=hp("let t = loan_read(life) { |s| let r = ref_from_ptr(read, p, s); array_span(r) }; "+END+"let v = read(element(t, usize(0))); "+FIN)
C['heap-inside/bad']=hp("let v = loan_read(life) { |s| let r = ref_from_ptr(read, p, s); let t = array_span(r); let e = loan_exclusive_read(life) { |x| destroy(p, x) }; let k = read(element(t, usize(0))); deallocate(allocation, erase_slot<Array<u8,4>>(e)); k }; finalize_domain(life);")
# shift
C['shift/bad']=f("let k = usize(u8(200) >> i); if (k < usize(4)) { "+R('k')+" } else { u8(0) }",c(8,0,'true')); C['shift/ok']=f("if (i < usize(8)) { let k = usize(u8(200) >> i); if (k < usize(4)) { "+R('k')+" } else { u8(0) } } else { u8(0) }",c(7,0,'true'))
if __name__=='__main__': go(C,limit=2)
