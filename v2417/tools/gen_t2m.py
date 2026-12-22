"""T2 の最小縮小版（片方向リンク・2ノード）。3ノードが確保数の制限で止まった後に追加した。
prev と3個目の確保を失う。残るのは、確保2回、2回目の失敗時の解放、結線、切離し、個別解放だけ。"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import gen_t2_lib as g
out = pathlib.Path(sys.argv[1]); O = g.O
def node(n, k): return g.node(n, k).replace(f'prev: {O}::None, ', '')
def program(bug=None):
    link = g.rd('jn', 'a', 'next') + g.wr('j1', 'b', 'next', 'jn') + g.wr('j2', 'a', 'next', g.some('b'))
    unlink = g.rd('rn', 'a', 'next') + g.arm('rn', g.rd('rm', 'q', 'next') + g.wr('r1', 'a', 'next', 'rm'))
    body = link + g.via('ab', 'a', 'next', 2)
    if bug != 'free_without_remove': body += unlink
    if bug != 'leak': body += g.end('b')
    if bug == 'double_free': body += g.AGAIN
    if bug == 'use_removed': body += g.rd('gone', 'b', 'payload') + 'assert(gone == u8(2));\n'
    body += g.via('ax', 'a', 'next', 0)
    body += g.rd('keep', 'a', 'payload') + 'assert(keep == u8(1));\n' + g.end('a') + 'finalize_domain(life);\nunit\n'
    fail = ('' if bug == 'leak_on_failure' else g.end('a')) + 'finalize_domain(life);\nunit\n'
    s = f'''struct Node {{ next: {O}, payload: u8 }}

fn main() -> unit {{
match try_allocate_one<Node>() {{
None => {{ unit }},
Some(grant_a) => {{
let life = lifetime_domain();
{node('a', 1)}match try_allocate_one<Node>() {{
None => {{
{fail}}},
Some(grant_b) => {{
{node('b', 2)}{body}}},
}}
}},
}}
}}
'''
    d = 0; r = []
    for l in s.split('\n'):
        l = l.strip(); lead = len(l) - len(l.lstrip('})'))
        r.append(('    ' * max(d - (1 if lead else 0), 0) + l) if l else '')
        d += l.count('{') - l.count('}')
    return '\n'.join(r)
V = {'t2m': {}} | {f't2m_{b}': dict(bug=b) for b in ('leak', 'double_free', 'free_without_remove', 'use_removed', 'leak_on_failure')}
for n, k in V.items(): (out / f'{n}.nl').write_text(program(**k))
