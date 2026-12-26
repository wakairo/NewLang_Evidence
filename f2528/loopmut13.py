# ../f2516/loopmut.py と同じ乱数を、第13回の形（loops13.py）と第12回の形の両方から始める。使い方は loopmut.py と同じ
import sys,os
D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(D,'../f2516'))
import loops
old=dict(loops.C)
import loops13
new=dict(loops.C); loops.C.update({'old-'+k:v for k,v in old.items()}); loops.C.update({f'{k}-{i}':v for k,v in new.items() if k!='nest' for i in range(2)})
# 出口より後で計算する値を、出口や loop の結果の証明が使わないか。助けの関係が続けて要る形も
SUB='let q = subspan(s, usize(0), k);'; RES='let g = len(s) - k;'
MORE={
'late-sub':('loop (i = usize(0), a = usize(0)) { if (c) { break a; } else { unit }; if (len(s) <= i) { break i; } else { unit }; let r = len(s) - i; let j = i + usize(1); if (r == usize(1)) { break j; } else { continue(j, i); } }',SUB),
'late-rem':('if (usize(0) < len(s)) { unit } else { return usize(0); }; loop (i = usize(0), a = usize(0)) { if (len(t) <= i) { break a; } else { unit }; let r = n % len(s); let e = read(element(s, a)); if (e < u8(3)) { break r; } else { continue(i + usize(1), r); } }',E1:='let e9 = read(element(s, k));'),
'late-arm':('loop (i = usize(0), a = usize(0), b = usize(0)) { if (i < len(s)) { let m = if (c) { let x = len(s) - i; if (x == usize(1)) { break b; } else { unit }; i + usize(1) } else { a }; continue(i + usize(1), m, a); } else { break b; } }',SUB),
'help3':('loop (i = usize(0), a = usize(0), b = usize(0), d = usize(0)) { if (i < len(s)) { if (c) { continue(i + usize(1), b, d, i); } else { continue(i + usize(1), d, a, b); } } else { break a; } }',SUB),
'help-two':('if (n <= len(s)) { unit } else { return usize(0); }; let m = loop (i = n) { if (c) { break i; } else { unit }; if (i == usize(0)) { break i; } else { unit }; continue(i - usize(1)); }; loop (j = usize(0), a = m) { if (j < a) { let e = read(element(s, j)); continue(j + usize(1), a); } else { break j; } }',SUB+' '+RES),
'min-max':('loop (i = usize(0), lo = usize(0), hi = len(s)) { if (lo < hi) { let w = hi - lo; let h = w / usize(2); let m = lo + h; let e = read(element(s, m)); if (e < u8(3)) { continue(i, m + usize(1), hi); } else { continue(i, lo, m); } } else { break lo; } }',SUB),
}
loops.C.update({f'more-{k}-{i}':(*v,[]) for k,v in MORE.items() for i in range(4)})
import late
for i,(n,b) in enumerate(dict(late.forms()).items()):   # LATE=1: 計算されなかった値を使う形だけから始める
    if '/before/' in n and 'let k = ' in b and 'sub' not in n:
        L,U=b.rsplit('; let e = ',1) if '; let e = ' in b else (None,None)
        if L: loops.C['late-'+str(i)]=(L.replace('let k = ','',1) if L.startswith('let k') else L.replace('let k = ','let k0 = ',1)+'; k0','let e = '+U.replace('; k',';'),[])
if 'LATE' in os.environ: [loops.C.pop(k) for k in list(loops.C) if not k.startswith('late-')]
exec(compile(open(os.path.join(D,'../f2516/loopmut.py')).read(),'loopmut','exec'))
