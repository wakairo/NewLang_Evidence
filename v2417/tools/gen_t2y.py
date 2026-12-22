"""T2 の対照用の最小形。payload の読取りと、読んだリンクでの条件つき書込みが止まった後に追加した。
切離しでは b.next を読まず None を直接書く（読んだ値を書くと、後で a.next をたどる所で P3-UNKNOWN-PROVENANCE になった）。
切離し後のリンクは読むだけにし、たどるのは free_without_remove だけ（None と分かる値でも Some の腕が検査されて止まるため）。
隣を実リンクからたどらず、作者が知っている a と b を直接使う。remque の「e だけから隣へ届く」部分は測っていない。"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import gen_t2_lib as g
out = pathlib.Path(sys.argv[1]); O = g.O
def node(n, k): return g.node(n, k).replace(f'prev: {O}::None, ', '')
def follow(v): return g.rd(v, 'a', 'next') + f'match {v} {{\nNone => {{ unit }},\nSome(q) => {{\n' + g.rd(v + '_in', 'q', 'next') + 'unit\n},\n};\n'
def program(bug=None):
    body = g.wr('j2', 'a', 'next', g.some('b')) + follow('ab')
    if bug != 'free_without_remove': body += g.wr('r1', 'a', 'next', O + '::None')
    if bug != 'leak': body += g.end('b')
    if bug == 'double_free': body += g.AGAIN
    if bug == 'use_removed': body += g.rd('gone', 'b', 'next')
    body += (follow('ax') if bug == 'free_without_remove' else g.rd('ax', 'a', 'next')) + g.end('a') + 'finalize_domain(life);\nunit\n'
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
V = {'t2y': {}} | {f't2y_{b}': dict(bug=b) for b in ('leak', 'double_free', 'free_without_remove', 'use_removed', 'leak_on_failure')}
for n, k in V.items(): (out / f'{n}.nl').write_text(program(**k))
