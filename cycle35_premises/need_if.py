"""need_if.py NOBODY TESTS: 新しい行の候補3つに、呼ぶ側の if を1つ足すと、本体なしで通る。"""
import subprocess,sys
K,T=sys.argv[1:3]
for f,a,b in (
 ('p2557/holding/heap-length-conditioned.nl','if (ok) { read(element','if (ok && usize(6) < len(span)) { read(element'),
 ('p2590/safe/field_of_line.nl','let t = subspan(s, p@start, p@extent); len(t)','if (p@start <= len(s) && p@extent <= len(s) - p@start) { let t = subspan(s, p@start, p@extent); len(t) } else { usize(0) }'),
 ('p2590/safe/three_ways.nl','usize(60) - pick(a, b, c) }','let p = pick(a, b, c); if (p <= usize(60)) { usize(60) - p } else { usize(0) } }')):
    s=open(T+'/'+f).read(); assert a in s
    print(f,*(subprocess.run([K,'--check','/dev/stdin'],input=t,capture_output=True,text=True).returncode for t in (s,s.replace(a,b))))
