"""本体なしで断られる正しいプログラムに、呼ぶ側の確かめを足すと通るか（#2596）。T と本体なしの版の場所を直して使う。"""
import subprocess,sys
T='/tmp/w/tests/'
C=[('7-1','p2590/safe/skip_forward.nl','let end = skip(s, from); end - from','let end = skip(s, from); if (end >= from) { end - from } else { usize(0) }'),
('7-1','p2590/safe/words.nl','let w = subspan(s, start, end - start);\n            continue(end, if (len(w) > usize(3)) { n + usize(1) } else { n });','if (start <= end && end <= len(s)) { let w = subspan(s, start, end - start); continue(end, if (len(w) > usize(3)) { n + usize(1) } else { n }); } else { break n; }'),
('7-2','p2590/kept/a2-short.nl','u8(usize(6) - v2)','if (v2 <= usize(6)) { u8(usize(6) - v2) } else { u8(0) }'),
('7-2','p2590/kept/a2-l1-f1.nl','u8(usize(6) - v2)','if (v2 <= usize(6)) { u8(usize(6) - v2) } else { u8(0) }'),
('7-2','p2590/kept/j1-l1-f1.nl','u8(usize(6) - v2)','if (v2 <= usize(6)) { u8(usize(6) - v2) } else { u8(0) }'),
('7-3','p1549/source/return-copy.nl','pages - usize(2)','if (pages >= usize(2)) { pages - usize(2) } else { usize(0) }'),
('7-3','p1554/source/wide-offset.nl','offset - usize(1)','if (offset >= usize(1)) { offset - usize(1) } else { usize(0) }'),
('7-3','p1561/source/mixed-window.nl','slices - usize(3)','if (slices >= usize(3)) { slices - usize(3) } else { usize(0) }'),
('14b','p2557/holding/heap-length-selected.nl','read(element(span, usize(6)))','if (usize(6) < len(span)) { read(element(span, usize(6))) } else { u8(0) }'),
('14b','p2557/holding/heap-length-owner-field.nl',None,None),('11','p2590/safe/bool_result.nl',None,None)]
for r,f,a,b in C:
    s=open(T+f).read()
    if a is None or a not in s: print(r,f,'見る'); print(s[:1800]); continue
    print(r,f,*[subprocess.run(['/tmp/b/newlangc','--check','/dev/stdin'],input=t,capture_output=True,text=True).returncode for t in(s,s.replace(a,b))])
print('---')
for r,f,ab in (('14b','p2557/holding/heap-length-owner-field.nl',[('read(element(s, usize(12)))','if (usize(12) < len(s)) { read(element(s, usize(12))) } else { u8(0) }'),('read(element(s, usize(3)))','if (usize(3) < len(s)) { read(element(s, usize(3))) } else { u8(0) }')]),('11','p2590/safe/bool_result.nl',[('if (equal && look@ok)','if (equal && look@ok && look@at < len(t))')])):
    s=t=open(T+f).read()
    for a,b in ab: assert a in t; t=t.replace(a,b)
    print(r,f,*[subprocess.run(['/tmp/b/newlangc','--check','/dev/stdin'],input=x,capture_output=True,text=True).returncode for x in(s,t)])
