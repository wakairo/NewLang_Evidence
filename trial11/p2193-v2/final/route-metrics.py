"""Pinned follow-up source routing counts from the two P matrices."""
from pathlib import Path
import gzip
import json

run = Path('rework/evidence')
source = Path('source/src/checked_c_node.c').read_text().splitlines()
anchors = {
   'recovery checked arm dispatch': 'const NLCheckedNodeView *edge = get(env, v->first_item);',
   'recovery Some common consume-out': '? consume_out(e, env, edge->symbol,',
   'recovery Some legacy local registration': ': add_local(e, env, edge->symbol, binding.type, false))',
   'recovery ordinary arm body walk': 'return block(e, env, edge->initializer, out)',
   'LiveTail recipient formal': '(NLCheckedResult){args[i].type, v->custody_call.packet}',
   'OneBacking actual Some binder': '(NLCheckedResult){binder.type, binder.value}, 0)',
   'old outer custody suffix': 'e->custody_authorized = true;',
}
lines = {}
for title, value in anchors.items():
    matches = [i for i, line in enumerate(source, 1) if value in line]
    assert len(matches) == 1, (title, matches)
    lines[title] = matches[0]


def read(suite, file):
    with gzip.open(run / f'gcov-{suite}' / f'{file}.c.gcov.json.gz', 'rt') as raw:
        return next(row for row in json.load(raw)['files']
                    if row['file'].endswith(f'/src/{file}.c'))


print((run / 'candidate.txt').read_text().strip())
for suite in ('matrix', 'pairwise'):
    backend = read(suite, 'checked_c_node')
    owners = read(suite, 'typed_owner')
    functions = {f['name']: f['execution_count'] for f in backend['functions'] + owners['functions']}
    counts = {line['line_number']: line['count'] for line in backend['lines']}
    print(suite)
    for title, line in lines.items():
        print(f'checked_c_node.c:{line} {title} {counts[line]}')
    for f in ('producer_call', 'live_binding', 'live_destructure', 'return_profile',
              'nl_producer_local_seal', 'transport_receive', 'transport_relay', 'consume_out'):
        print(f, functions[f])
    assert counts[lines['recovery Some common consume-out']] > 0
    assert counts[lines['recovery Some legacy local registration']] == 0
    assert counts[lines['old outer custody suffix']] == 0
