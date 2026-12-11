"""Qualify alternate supported spellings on the unchanged P2193 executable."""
from pathlib import Path
import re
import sys

runner = Path(sys.argv.pop(1)).resolve()
inputs = Path(sys.argv.pop(1)).resolve()
source = runner.read_text()
setup, remaining = source.split('\nterminal = ', 1)
_, execution = remaining.split('\ndef run(args, env=None):', 1)
harness = {'__file__': str(runner), '__name__': '__main__'}
exec(compile(setup, str(runner), 'exec'), harness)


def alternate_layout(text):
    start = text.index('fn detach_and_return_tail(')
    end = min((text.index('fn ' + name + '(') for name in
               ('receive_and_release_tail', 'receive_into_custody')
               if 'fn ' + name + '(' in text), default=-1)
    assert start < end
    text = text[:start] + text[end:] + '\n' + text[start:end]
    field_order = r'owned_ptr: p,\s*owned_allocation: a,\s*owned_domain: d'
    text, changes = re.subn(field_order,
                           'owned_domain: d, owned_ptr: p, owned_allocation: a',
                           text)
    assert changes == 1
    names = {'Node': 'Cell', 'next': 'link', 'payload': 'data',
             'detach_and_return_tail': 'detach', 'receive_and_release_tail': 'end_tail',
             'forward_package': 'relay', 'packet': 'detached'}
    return re.sub(r'\b\w+\b', lambda word: names.get(word[0], word[0]), text)


cases = []
for context_index, (context, base, policy, recipient) in enumerate(harness['contexts']):
    for mode in ('direct', 'lexical', 'live-relay', 'raw-relay'):
        for alternate in (False, True):
            hops = 1 + (context_index % 2 == alternate)
            ending = harness['ending'](base, local=bool(context_index & 1),
                                       returns=not alternate)
            if mode in ('lexical', 'live-relay'):
                ending = harness['packet_suffix'](ending, hops, mode == 'live-relay')
            if mode == 'live-relay':
                ending = harness['add_relay'](ending, 'LiveTail', alternate,
                                              bool(context_index & 2) != alternate)
            if mode == 'raw-relay':
                site = 'head' if hops == 1 else 'tail'
                ending = harness['backing_prefix'](ending, site, hops)
                ending = harness['add_relay'](ending, 'OneBacking', alternate,
                                              bool(context_index & 2) != alternate)
            if alternate:
                ending = alternate_layout(ending)
            name = f'{context}-{mode}-' + ('reordered' if alternate else 'original')
            inputs.mkdir(parents=True, exist_ok=True)
            path = inputs / (name + '.nl')
            if path.exists():
                assert path.read_bytes() == ending.encode()
            else:
                path.write_bytes(ending.encode())
            cases.append(harness['Case']('pairwise', name, ending, policy, recipient))

harness['cases'] = cases
harness['negatives'] = []
exec(compile('def run(args, env=None):' + execution, str(runner), 'exec'), harness)
