"""Report source-selected functions and lines for a fixed CI-independent compiler run."""
import gzip
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

instrument=Path(sys.argv[1]).resolve(strict=True)
source=Path(sys.argv[2]).resolve(strict=True)
out=Path(sys.argv[3]).resolve()
out.mkdir()
paths=[Path(p).resolve(strict=True) for p in sys.argv[4:]]

def anchor(file, spelling):
    lines=(source/'src'/file).read_text().splitlines()
    found=[i for i,l in enumerate(lines,1) if spelling in l]
    if len(found)!=1:
        return None
    return found[0]

markers={
 'prescan':('semantic_check.c','    if (may_specialize(check->context))'),
 'summary_create':('semantic_check.c','NLSummaries *const all = nl_summaries_create(false);'),
 'specialized_cancel':('semantic_check.c','        if (all->specialized ||'),
 'cancel_clear':('semantic_check.c','memset(unit->checked, 0, total * sizeof'),
 'summary_retained':('semantic_check.c','*check->context->told = all;'),
 'body_definition':('semantic_check.c','if (!check_definition(&check, &unit, d->function))'),
 'summary_exchange':('told_call_internal.h','note_effect(check, place, EFFECT_EXCHANGE);'),
 'raw_join':('semantic_check.c','const NLCheckStatus raw = nl_raw_join(c, post, count, shared_values);'),
 'break_join_condition':('semantic_check.c','if (copy_frame &&'),
 'owner_selected':('semantic_check.c','loop->rebuilt_owner = true;'),
 'recheck_body':('semantic_check.c','!freshen_owner_scalars(body, slots[0], span)'),
 'fresh_scalar':('semantic_check.c','NLSemanticValueView){.type = type}, span);'),
 'frame_test':('semantic_check.c','!ordinary_arm_post(&frame, edge, initial, actual, actual, updates)'),
 'break_frame_test':('semantic_check.c','c, moved_domain_product, posts[i], break_values[i]))'),
 'exit_reissue':('semantic_check.c','value = exit_domain_product(check, moved_domain_product, posts,'),
 'summary_idle':('told_call_internal.h','!heap_array_idle(check, place, span))'),
}
anchors={name:(file,anchor(file,s)) for name,(file,s) in markers.items()}
wanted={'called_function','told_effects','exchange_place','apply_summary_effect',
        'decide_by_summaries','may_specialize','collect_summaries','source_loop',
        'source_stutter_loop','source_current_loop','source_linear_break',
        'freshen_owner_scalars','nl_control_domain_product_frame','exit_domain_product'}
obj=instrument/'semantic_check.gcno'
raw=instrument/'semantic_check.gcda'
all_runs={}
for path in paths:
    all_runs[path.stem]={}
    for mode in ('check','emit','audit'):
        raw.unlink(missing_ok=True)
        c=out/'result.c'
        args={'check':['--check'],'emit':['--emit-c17-to',c],
              'audit':['--audit-summaries']}[mode]
        p=subprocess.run([instrument/'newlangc',*args,path],capture_output=True,timeout=75)
        (out/f'{path.stem}-{mode}.stderr').write_bytes(p.stderr)
        (out/f'{path.stem}-{mode}.stdout').write_bytes(p.stdout)
        assert raw.is_file()
        subprocess.run(['gcov-14','-j','-b','-c',obj],cwd=out,check=True,capture_output=True)
        z=out/'semantic_check.gcov.json.gz'
        with gzip.open(z,'rt') as f:
            report=json.load(f)
        z.unlink()
        table={Path(x['file']).name:x for x in report['files']}
        funcs={fn['name']:fn['execution_count'] for t in table.values() for fn in t['functions'] if fn['name'] in wanted}
        counts={}
        for name,(file,line) in anchors.items():
            data=next((a for a in table.get(file,{}).get('lines',[]) if a['line_number']==line),None)
            if data:
                counts[name]={'count':data['count'],'branches':data['branches']}
        result={'exit':p.returncode,'c_sha256':sha256(c.read_bytes()).hexdigest() if c.exists() else None,
                'functions':funcs,'lines':counts}
        all_runs[path.stem][mode]=result
        c.unlink(missing_ok=True)
print(json.dumps({'anchors':anchors,'runs':all_runs},indent=2))
