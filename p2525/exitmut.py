# loopmut.py と同じ。loops13.py の形と、腕で決まる値を足し、早い抜け（break、continue、return）を好きな場所に差し込む。
# SEC=秒 python3 exitmut.py 開始 終了 newlangc [mainのnewlangc]
import sys,os,re,random
sys.path.insert(0,'/home/user/w/c13/f2528')
import loops
src=open('/home/user/w/c13/f2528/loops13.py').read().split("if __name__=='__main__'")[0]
exec(compile(src,'loops13','exec'))
import loopmut
A='let e = read(element(s, k)); '
NEW={
 'late-value':('if (n <= len(s)) { loop (i = usize(0)) { if (n < len(s)) { unit } else { return usize(0); }; let y = if (c) { len(s) - n } else { len(s) - i }; if (i < usize(1)) { continue(i + usize(1)); } else { break y; } } } else { return usize(0); }','let g = if (n < len(s)) { read(element(s, n)) } else { u8(0) }; if (k <= len(s)) { let w = subspan(s, usize(0), len(s) - k); unit } else { unit }; '),
 'late-use':('loop (i = usize(0)) { if (len(s) <= n) { return usize(0); } else { unit }; let y = if (c) { len(s) - n } else { len(s) - n }; break y; }','let g = read(element(s, n)); '),
 'late-carry':('loop (i = usize(0), a = usize(0)) { if (i < len(s)) { let y = if (c) { i } else { a }; let r = len(s) - y; if (r == usize(1)) { break y; } else { unit }; continue(i + usize(1), y); } else { return usize(0); } }','let g = read(element(s, k)); '),
 'late-match':('loop (i = usize(0), a = usize(0)) { if (i < len(s)) { let o = if (c) { Option<usize>::Some(i) } else { Option<usize>::None }; let y = match o { None => { a }, Some(v) => { v }, }; let r = len(s) - y; if (r == usize(1)) { break y; } else { unit }; continue(i + usize(1), y); } else { return usize(0); } }','let g = read(element(s, k)); '),
 'trim':('loop (m = len(s)) { if (m == usize(0)) { break m; } else { unit }; let q = m - usize(1); let e = read(element(s, q)); if (e == u8(0)) { continue(q); } else { break m; } }','let w = subspan(s, usize(0), k); '),
 'wrap':('if (len(s) == usize(0)) { return usize(0); } else { unit }; loop (i = usize(0), h = usize(0)) { if (i < usize(4)) { let e = read(element(s, h)); let k = h + usize(1); let y = if (k < len(s)) { k } else { usize(0) }; continue(i + usize(1), y); } else { break h; } }','let g = read(element(s, k)); '),
 'nest-early':('if (n <= len(s)) { loop (i = usize(0), m = n) { let y = if (usize(0) < m) { m - usize(1) } else { m }; let r = len(s) - y; if (i < usize(2)) { continue(i + usize(1), y); } else { break y; } } } else { return usize(0); }','let g = len(s) - k; '),
}
loopmut.BASE+=[(v[0],v[1]) for v in list(loops.C.values())]+list(NEW.values())*12
old=loopmut.mutate
def mutate(R,t):
    if R.random()<.7:
        at=[m.end() for m in re.finditer(r'; |\{ ',t) if 'loop (' in t[:m.start()] and re.match(r'let |if |continue|break',t[m.end():])]
        if at:
            p=R.choice(at); L=t[t.rindex('loop (',0,p):]; ns=re.findall(r'(\w+) = ',L[:L.index(') {')]); v=R.choice(ns+['usize(0)','n','usize(1)','len(s)'])
            cond=R.choice(['c','c',R.choice(ns)+' < usize(2)','n < len(s)',R.choice(ns)+' < n'])
            out=R.choice([f'break {v};',f'break {v};','return usize(0);','continue('+', '.join(R.choice([x,x,x+' + usize(1)' if x==ns[0] else 'n']) for x in ns)+');'])
            t=t[:p]+f'if ({cond}) {{ {out} }} else {{ unit }}; '+t[p:]
    return old(R,t) if R.random()<.8 else t
loopmut.mutate=mutate
if __name__=='__main__': exec(compile(open(loopmut.__file__).read().split("if __name__=='__main__':")[1].replace('\n    ','\n').strip(),'main','exec'),vars(loopmut))
