import json, os, sys, shutil
import gen_a, gen_b, gen_c, gen_d
out = sys.argv[1]
for d in ('good','bad','bad_emptymain','bad_twin'):
    shutil.rmtree(os.path.join(out,d), ignore_errors=True)
good, bad = {}, {}
def w(p, s):
    p = os.path.join(out, p); os.makedirs(os.path.dirname(p), exist_ok=True); open(p,'w').write(s)
def runs(r, fails): return [dict(k=k,fail_nth=0,value=v,allocs=a,frees=f) for k,v,a,f in r]+[dict(k=k,fail_nth=n,value=v,allocs=a,frees=f) for k,n,v,a,f in fails]
for g,x in gen_a.A.items():
    for form,src in x['files'].items():
        p=f'good/a_write_then_exit/{g}/{form}.pnk'; w(p,src)
        good[p]=dict(set='a',group=g,form=form,writes=x['writes'],returns=x['returns'],target=x['target'],runs=runs(x['runs'],x['fails']))
for n,x in gen_b.B.items():
    p=f'good/b_range_elements/{n}.pnk'; w(p,x['src'])
    good[p]=dict(set='b',container=x['container'],index=x['index'],op=x['op'],runs=runs(x['runs'],x['fails']))
for n,x in gen_d.D.items():
    p=f'good/d_programs/{n}.pnk'; w(p,x['src']); good[p]=dict(set='d',what=x['what'],runs=runs(x['runs'],x['fails']))
for n,x in gen_c.C.items():
    w(f'bad/{n}.pnk',x['src']); w(f'bad_twin/{n}.pnk',x['twin'])
    i=x['src'].index('\nfn main() -> unit {'); w(f'bad_emptymain/{n}.pnk',x['src'][:i]+'\nfn main() -> unit {\n    unit\n}\n')
    bad[n]=dict(category=x['category'],line=x['line'],operation=x['op'],why=x['why'])
json.dump(good,open(os.path.join(out,'expected_good.json'),'w'),ensure_ascii=False,indent=1)
json.dump(bad,open(os.path.join(out,'expected_bad.json'),'w'),ensure_ascii=False,indent=1)
print(len(good),len(bad), sum(len(g['runs']) for g in good.values()))
