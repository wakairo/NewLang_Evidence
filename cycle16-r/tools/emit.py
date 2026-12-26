import json, os, sys, shutil
import gen_a, gen_b, gen_c, gen_d
out = sys.argv[1]
for d in ('good','bad','bad_emptymain','bad_twin'):
    shutil.rmtree(os.path.join(out,d), ignore_errors=True)
good, bad = {}, {}
# 結果を1つの整数にまとめる足場。試す形そのものではない
HELP = {
'add(': "fn add(a: u64, b: u64) -> u64 {\n    if (a <= u64(1000000000) && b <= u64(1000000000)) { a + b } else { u64(999999999999) }\n}\n",
'mul(': "fn mul(a: u64, b: u64) -> u64 {\n    if (a <= u64(1000000000) && b <= u64(1000000000)) { a * b } else { u64(999999999999) }\n}\n",
'inc(': "fn inc(n: u32) -> u32 {\n    if (n < u32(1000000)) { n + u32(1) } else { n }\n}\n",
'up10(': "fn up10(n: u32) -> u32 {\n    if (n < u32(1000000)) { n + u32(10) } else { n }\n}\n"}
import re
def help_(s): return s+''.join('\n'+h for k,h in HELP.items() if re.search(r'\b'+re.escape(k),s))
def w(p, s):
    p = os.path.join(out, p); os.makedirs(os.path.dirname(p), exist_ok=True); open(p,'w').write(s)
def runs(r, fails): return [dict(k=k,fail_nth=0,value=v,allocs=a,frees=f) for k,v,a,f in r]+[dict(k=k,fail_nth=n,value=v,allocs=a,frees=f) for k,n,v,a,f in fails]
for g,x in gen_a.A.items():
    for form,src in x['files'].items():
        p=f'good/a_write_then_exit/{g}/{form}.pnk'; w(p,help_(src))
        good[p]=dict(set='a',group=g,form=form,writes=x['writes'],returns=x['returns'],target=x['target'],runs=runs(x['runs'],x['fails']))
for n,x in gen_b.B.items():
    p=f'good/b_range_elements/{n}.pnk'; w(p,help_(x['src']))
    good[p]=dict(set='b',container=x['container'],index=x['index'],op=x['op'],runs=runs(x['runs'],x['fails']))
for n,x in gen_d.D.items():
    p=f'good/d_programs/{n}.pnk'; w(p,help_(x['src'])); good[p]=dict(set='d',what=x['what'],runs=runs(x['runs'],x['fails']))
for n,x in gen_c.C.items():
    w(f'bad/{n}.pnk',x['src']); w(f'bad_twin/{n}.pnk',x['twin'])
    i=x['src'].index('\nfn main() -> unit {'); w(f'bad_emptymain/{n}.pnk',x['src'][:i]+'\nfn main() -> unit {\n    unit\n}\n')
    bad[n]=dict(category=x['category'],line=x['line'],accept_lines={'c02':[14,15],'c03':[5,6],'c05':[9,10]}.get(n[:3],[x['line']]),operation=x['op'],why=x['why'])
import gen_x
for n,x in gen_x.X.items():
    p=f'good/x_spec_reading/{n}.pnk'; w(p,x['src']); good[p]=dict(set='x',what=x['what'],runs=runs(x['runs'],[]))
json.dump(good,open(os.path.join(out,'expected_good.json'),'w'),ensure_ascii=False,indent=1)
json.dump(bad,open(os.path.join(out,'expected_bad.json'),'w'),ensure_ascii=False,indent=1)
print(len(good),len(bad), sum(len(g['runs']) for g in good.values()))
