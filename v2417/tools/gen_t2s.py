"""T2 の縮小版（片方向リンク）。双方向ノードが構文で止まった後に追加した。prev を失うため、e だけからの O(1) 切離しは表せない。
挿入 insert_after(p, e) と、p の直後を外す remove_after(p) を使う。確保3回・個別解放・失敗時の契約は T2 と同じ。"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import gen_t2_lib as g
out = pathlib.Path(sys.argv[1]); O = g.O
def node(n, k): return g.node(n, k).replace(f'prev: {O}::None, ', '')
def ins(t, e, p): return g.rd(f'{t}n', p, 'next') + g.wr(f'{t}1', e, 'next', f'{t}n') + g.wr(f'{t}2', p, 'next', g.some(e))
def rem(t, p): return g.rd(f'{t}n', p, 'next') + g.arm(f'{t}n', g.rd(f'{t}m', 'q', 'next') + g.wr(f'{t}1', p, 'next', f'{t}m'))
FN = f'''fn insert_after(p: ptr<Node>, e: ptr<Node>, s: ref<read,LifetimeDomain>) -> unit {{
let rp = ref_from_ptr(read, p, s);
let after = read(rp@next);
let we = ref_from_ptr(write, e, s);
let o1 = replace(we@next, after);
let wp = ref_from_ptr(write, p, s);
let o2 = replace(wp@next, {O}::Some(e));
unit
}}
'''
HF = f'''fn set_link(edge: ref<write,{O}>, value: {O}) -> {O} {{
replace(edge, value)
}}
'''
def program(kind='inline', bug=None):
    pre = {'inline': '', 'fn': FN, 'helper': HF}[kind]
    I = ins
    if kind == 'fn': I = lambda t, e, p: g.call(t, f'insert_after({p}, {e}, s)')
    if kind == 'helper': I = lambda t, e, p: g.rd(f'{t}n', p, 'next') + ''.join(
        f'let {t}{i} = loan_read(life) {{ |s| let w = ref_from_ptr(write, {q}, s); set_link(w@next, {x}) }};\n' for i, q, x in ((1, e, f'{t}n'), (2, p, g.some(e))))
    body = I('j', 'c', 'a') + I('k', 'b', 'a') + g.via('ab', 'a', 'next', 2) + g.via('bc', 'b', 'next', 3)
    if bug != 'free_without_remove': body += rem('r', 'a')
    if bug != 'leak': body += g.end('b')
    if bug == 'double_free': body += g.AGAIN
    if bug == 'use_removed': body += g.rd('gone', 'b', 'payload') + 'assert(gone == u8(2));\n'
    body += g.via('ac', 'a', 'next', 3) + g.end('c') + g.end('a') + 'finalize_domain(life);\nunit\n'
    return g.render(f'struct Node {{ next: {O}, payload: u8 }}', pre, node, body, bug)
V = {'t2s_inline': {}, 't2s_fn': dict(kind='fn'), 't2s_helper': dict(kind='helper')}
V |= {f't2s_{b}': dict(bug=b) for b in ('leak', 'double_free', 'free_without_remove', 'use_removed', 'leak_on_failure')}
for n, k in V.items(): (out / f'{n}.nl').write_text(program(**k))
