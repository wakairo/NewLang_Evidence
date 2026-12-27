import re
print('# 本体を開いた呼出しの一覧（web、book、twice）\n\n`least` と `least_u64` は、全部の呼出しを載せた。無いと断られることを確かめたのは124行と518行。要約の試作（適合のPの2版目）の記録（`NL_LOG=1`）から作った。同じ場所は1行にまとめた。\n')
for p in('web','book','twice'):
    src=open(f'tt/archive/cycle17-scale/{p}.nl').read(); L=src.encode(); S={}; entry=set()
    F=[(m[1].decode(),m.start()) for m in re.finditer(rb'\bfn (\w+)\s*\(',L)]
    rows=[l.split()[1:] for l in open(f'sum.{p}.log') if l.startswith('CALL')]
    rows=[(f,w,int(at.split(':')[0]),int(at.split(':')[1])) for f,w,d,at in rows]
    by={}
    for f,w,n,at in rows: by.setdefault(n,set()).add((at,f))
    where={}
    for n,q in by.items():
        c=[b for _,s0 in F for b in [L.index(b'{',s0)] if all(L[b+a0:].startswith(f0.encode()) for a0,f0 in q)] if n else []
        assert not n or len(c)==1 or all(w in('summary','no-summary') for f,w,m,at in rows if m==n),(p,n,c)
        if n: where[n]=c[0]
    def place(n,at): return where[n]+at
    for f,w,n,at in rows:
        if w in('summary','no-summary'): continue
        if n: S.setdefault((place(n,at),f),w)
        else: entry.add((f,w))
    if p=='book':
        for m in re.finditer(r'(?<!fn )\b(least|least_u64)\(',src): S[len(src[:m.start()].encode()),m[1]]='least'
    print(f'## {p}：{len(S)+len(entry)}か所\n\n| 行 | 呼ぶ関数 | 呼ばれる関数 | 足りない物 |\n| ---: | --- | --- | --- |')
    def why(w): return {'least':'結果は引数以下（`<=`）','result-owner':'返した持ち主の中のHeapArrayの状態（長さ）'}.get(w) or ('Cの型 `Headers` への `ref`。Pankは中身を知らないので、足りない事実は無い（試作の抜け）' if p!='book' else '`ref<write, Book>` の中のHeapArrayを入れ替えないこと')
    for (at,f),w in sorted(S.items()):
        t=L[:at].decode(); g=re.findall(r'\bfn (\w+)',t)[-1]; print(f'| {t.count(chr(10))+1} | `{g}` | `{f}` | {why(w)} |')
    for f,w in sorted(entry): print(f'| — | （Cからの入口） | `{f}` | {why(w)} |')
    print()
