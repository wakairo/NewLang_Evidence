"""費用の実測。python3 -B cost.py B2480_DIR V2480_DIR N OUT.tsv
Cの同じ本文で「1語だけ増やす」と「数も更新する」を分け、試作の生成Cでも「数えない」「1語だけ」「数える」を比べる。1つのCPUに固定し、版を交互に走らせる。"""
import os, pathlib, statistics as st, subprocess, sys, tempfile
B, V, N, OUT = sys.argv[1], pathlib.Path(sys.argv[2]).resolve(), int(sys.argv[3]), sys.argv[4]; sys.path.insert(0, B)
from mini import Checker, parse
from run import Gen
import vlist as L
DRV = r'''
#include <malloc.h>
#include <time.h>
static double now(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec*1e9+t.tv_nsec;}
static uint32_t lcg=1; static uint32_t rnd(void){lcg=lcg*1664525u+1013904223u;return lcg>>8;}
int main(int c,char**v){ size_t n=strtoul(v[1],0,10), ops=strtoul(v[2],0,10); double a; size_t m0; uint32_t s=0; (void)c; INIT
 void **at=(malloc)(n*sizeof *at); size_t rep=ops/n+1;
 m0=mallinfo2().uordblks; for(size_t i=0;i<n;i++){ APPEND(i%250+1); at[i]=LAST; } double mem=(double)(mallinfo2().uordblks-m0)/n;
 a=now(); for(size_t r=0;r<rep;r++) s+=COUNT(r%250+1); double walk=(now()-a)/((double)rep*n);
 for(size_t i=n;i>1;i--){ size_t j=rnd()%i; void*t=at[i-1]; at[i-1]=at[j]; at[j]=t; }
 /* 任意の位置のノードを外して解放し、末尾へ足す。番地もここで乱れる */
 a=now(); for(size_t i=0;i<ops;i++){ size_t k=i%n; REMOVE(at[k]); APPEND(i%250+1); at[k]=LAST; } double churn=(now()-a)/ops;
 /* 確保も解放もせず、任意の位置から末尾へ移す。リンクの書込みだけ */
 for(size_t i=n;i>1;i--){ size_t j=rnd()%i; void*t=at[i-1]; at[i-1]=at[j]; at[j]=t; }
 a=now(); for(size_t i=0;i<ops;i++) MOVE(at[i%n]); double move=(now()-a)/ops;
 a=now(); for(size_t r=0;r<rep;r++) s+=COUNT(r%250+1); double walk2=(now()-a)/((double)rep*n);
 a=now(); CLEAR; double clear=(now()-a)/n;
 printf("%f %f %f %f %f %f %u\n",mem,walk,churn,move,walk2,clear,s); return 0; }
'''
def csrc(kind):
    t = (V / 'changes/change2/list.c').read_text().replace('#include "list.h"', (V / 'changes/change2/list.h').read_text().replace('    unsigned char key;\n', '    unsigned char key;\n' + ('    size_t refs;\n' if kind else '')))
    if kind == 2:   # リンクを書く全箇所で、先の数を増減する。解放の前に数が0かを見る
        def r(a, b, n=1):
            nonlocal t; assert t.count(a) == n, (t.count(a), a); t = t.replace(a, b)
        r('#include <stdlib.h>\n', '#include <stdlib.h>\n#define SET(at, to) do { Node *new_ = (to); if (new_) ++new_->refs; if (at) --(at)->refs; (at) = new_; } while (0)\n')
        r('    node->next = NULL;\n    node->prev = list->tail;\n', '    SET(node->next, NULL);\n    SET(node->prev, list->tail);\n')
        r('        list->tail->next = node;\n', '        SET(list->tail->next, node);\n')
        r('        node->prev->next = node->next;\n', '        SET(node->prev->next, node->next);\n'); r('        node->next->prev = node->prev;\n', '        SET(node->next->prev, node->prev);\n')
        r('    node->key = key;\n', '    node->key = key;\n    node->next = node->prev = NULL;\n    node->refs = 0;\n')
        r('    unlink_node(list, node);\n    free(node);\n', '    unlink_node(list, node);\n    if (node->refs)\n        abort();\n    if (node->next)\n        --node->next->refs;\n    if (node->prev)\n        --node->prev->refs;\n    free(node);\n')
        r('        Node *next = node->next;\n        free(node);\n', '        Node *next = node->next;\n        list_remove(list, node);\n')
    return '#include <stdint.h>\n#include <stdio.h>\n' + t + '''
#define INIT List l={0,0};
#define APPEND(k) list_append(&l,k)
#define LAST l.tail
#define REMOVE(p) list_remove(&l,p)
#define MOVE(p) do{ unlink_node(&l,p); link_last(&l,p);}while(0)
#define COUNT(k) (uint32_t)list_count(&l,k)
#define CLEAR list_clear(&l)
''' + DRV
MOVE = '''fn move_last(D: domain, head: opt<Node>@D, tail: opt<Node>@D, p: ptr<Node>@D) -> (opt<Node>@D, opt<Node>@D) {
  let h = if same(head, some(p)) { yield p.next; } else { yield head; }
  let t = if same(tail, some(p)) { yield p.prev; } else { yield tail; }
  match p.prev { none {} some(a) { a.next = p.next; } }
  match p.next { none {} some(b) { b.prev = p.prev; } }
  p.prev = t; p.next = none<Node>@D;
  match t { none { return some(p), some(p); } some(q) { q.next = some(p); return h, some(p); } }
}
'''
def msrc():
    c = Checker(parse(L.CH['change2'].replace('fn main', MOVE + 'fn main'))); c.check()
    return '#define HOST\n' + Gen(c).program().replace('#define REFS\n', '#ifdef PAD\n#define REFS size_t refs;\n#else\n#define REFS\n#endif\n') + r'''
uint32_t nl_input(void){return 0;} void nl_out(uint32_t v){(void)v;} void *nl_alloc(size_t n){return malloc(n);}
#define INIT struct NLdom ds={0}; V d=(V)&ds,h=0,t=0,x,k_; (void)k_;
#define APPEND(k) f_list_append(d,h,t,(V)(k),&h,&t,&k_)
#define LAST (void*)t
#define REMOVE(p) f_list_remove(d,h,t,(V)(p),&d,&h,&t,&x,&k_)
#define MOVE(p) f_move_last(d,h,t,(V)(p),&h,&t)
static uint32_t cnt(V d,V h,V k){V r;f_list_count(d,h,k,&r);return (uint32_t)r;}
#define COUNT(k) cnt(d,h,(V)(k))
#define CLEAR f_list_clear(d,h,t,&d,&h,&t)
''' + DRV
VERS = [('C版', csrc(0), []), ('C版＋1語', csrc(1), []), ('C版＋1語＋加減算', csrc(2), []), ('試作 数えない', msrc(), ['-DUNCHECKED']), ('試作 1語だけ', msrc(), ['-DUNCHECKED', '-DPAD']), ('試作 数える', msrc(), [])]
if sys.argv[5:] == ['uncounted']:      # 数えない版。番人の置き方、書き方（直接／join）、言語（C／試作）を分ける
    sys.argv = ['r', B, str(V), 'none']; sys.path.insert(0, str(V / 'pank')); import uncounted_run as R, uncounted_src as U, join_src as J
    R.use(False)
    MV = {'direct': """fn move_last(D: domain, tail: ptr<Node>@D, x: ptr<Node>@D) -> () {
  let n = x.next; let p = x.prev;
  match p { none {} some(q) { q.next = n; } } match n { none {} some(q) { q.prev = p; } }
  let l = tail.prev; x.prev = l; x.next = some(tail); tail.prev = some(x);
  match l { none {} some(q) { q.next = some(x); } } return ; }
""", 'join': """fn move_last(D: domain, tail: ptr<Node>@D, x: ptr<Node>@D) -> () {
  unlink(D, x); let l = tail.prev; join2(D, l, some(x)); join2(D, some(x), some(tail)); return ; }
"""}
    def usrc(M, mv):
        c = Checker(parse(M.CH['change2'].replace('fn serve', MV[mv] + 'fn serve'))); c.check()
        return '#define HOST\n' + R.v.Gen(c).program() + r"""
uint32_t nl_input(void){return 0;} void nl_out(uint32_t v){(void)v;} void *nl_alloc(size_t n){return malloc(n);}
#define INIT struct NLdom ds={0}; V d=(V)&ds,h,t,k_; h=(V)calloc(1,sizeof(struct Node)); f_insert_after(d,h,0,&k_); t=((struct Node*)h)->next;
#define APPEND(k) f_list_append(d,t,(V)(k),&k_)
#define LAST (void*)((struct Node*)t)->prev
#define REMOVE(p) f_list_remove(d,h,t,(V)(p),&d,&k_)
#define MOVE(p) f_move_last(d,t,(V)(p))
static uint32_t cnt(V d,V h,V t,V k){V r;f_list_count(d,h,t,k,&r);return (uint32_t)r;}
#define COUNT(k) cnt(d,h,t,(V)(k))
#define CLEAR f_list_clear(d,h,t,&d)
""" + DRV
    CS = r"""#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
typedef struct Node { uint32_t key; struct Node *prev, *next; } Node;
"""
    CDIRECT = r"""static int insert_after(Node *p, uint32_t key) { Node *e = malloc(sizeof *e), *n; if (!e) return 0;
  e->key = key; n = p->next; e->prev = p; e->next = n; p->next = e; if (n) n->prev = e; return 1; }
static void unlink_node(Node *x) { Node *n = x->next, *p = x->prev; if (p) p->next = n; if (n) n->prev = p; }
static int list_remove(Node *h, Node *t, Node *x) { if (x == h || x == t) return 0; unlink_node(x); free(x); return 1; }
static void move_last(Node *t, Node *x) { Node *l; unlink_node(x); l = t->prev; x->prev = l; x->next = t; t->prev = x; if (l) l->next = x; }
"""
    CJOIN = r"""static void join(Node *a, Node *b) {
  if (a) { Node *o = a->next; if (o) o->prev = 0; a->next = b; }
  if (b) { Node *o = b->prev; if (o) o->next = 0; b->prev = a; } }
static int try_remove(Node *x) { if (x->next || x->prev) return 0; free(x); return 1; }
static int insert_after(Node *p, uint32_t key) { Node *e = malloc(sizeof *e), *n; if (!e) return 0;
  e->key = key; e->prev = e->next = 0; n = p->next; join(e, n); join(p, e); return 1; }
static int list_remove(Node *h, Node *t, Node *x) { if (x == h || x == t) return 0; join(x->prev, x->next); return try_remove(x); }
static void move_last(Node *t, Node *x) { Node *l; join(x->prev, x->next); l = t->prev; join(l, x); join(x, t); }
"""
    CEND = r"""static uint32_t list_count(Node *h, Node *t, uint32_t k) { uint32_t n = 0; for (Node *p = h->next; p && p != t; p = p->next) n += p->key == k; return n; }
static void list_clear(Node *h, Node *t) { while (h->next && list_remove(h, t, h->next)) ; }
#define INIT Node *h=calloc(1,sizeof *h),*t; insert_after(h,0); t=h->next;
#define APPEND(k) (t->prev && insert_after(t->prev,k))
#define LAST t->prev
#define REMOVE(p) list_remove(h,t,p)
#define MOVE(p) move_last(t,p)
#define COUNT(k) list_count(h,t,k)
#define CLEAR list_clear(h,t)
""" + DRV
    VERS = [VERS[0], ('C・番人・直接', CS + CDIRECT + CEND, []), ('C・番人・join', CS + CJOIN + CEND, []), ('試作・直接', usrc(U, 'direct'), []), ('試作・join', usrc(J, 'join'), [])]
    LINE = 1.2
COLS = ['確保のメモリ B/個', '走査（番地順） ns', '外して解放＋足す ns', '移すだけ ns', '走査（番地が乱れた後） ns', '全解放 ns']
def count_ops():   # 時間とは別のbuildで、数の加減算を1操作あたり何回するかを数える
    d = DRV.replace('INIT\n', 'INIT extern size_t adds; size_t c0;\n', 1)
    for a, b in (("a=now(); for(size_t i=0;i<ops;i++){", "churn"), ("a=now(); for(size_t i=0;i<ops;i++) MOVE", "move")): assert a in d; d = d.replace(a, 'c0=adds; ' + a)
    d = d.replace('double churn=(now()-a)/ops;', 'double churn=(double)(adds-c0)/ops;').replace('double move=(now()-a)/ops;', 'double move=(double)(adds-c0)/ops;')
    m = msrc(); a = '->refs += (size_t)(by); }'; assert m.count(a) == 1
    m = m.replace(DRV, d).replace(a, a[:-1] + ' adds++; }').replace('if (p) ((struct T *)(p))', 'if (p) { ((struct T *)(p))').replace('adds++; }', 'adds++; } }').replace('#define HOST\n', '#define HOST\n#include <stddef.h>\nsize_t adds;\n')
    c = csrc(2).replace(DRV, d).replace('++new_->refs;', '{ ++new_->refs; adds++; }').replace('--(at)->refs;', '{ --(at)->refs; adds++; }').replace('--node->next->refs;', '{ --node->next->refs; adds++; }').replace('--node->prev->refs;', '{ --node->prev->refs; adds++; }').replace('#include <stdio.h>\n', '#include <stdio.h>\nsize_t adds;\n', 1)
    for n, s in (('C版＋1語＋加減算', c), ('試作 数える', m)):
        p = f'{t}/n'; pathlib.Path(p + '.c').write_text(s); subprocess.run(['gcc-14', '-std=gnu17', '-O2', '-w', '-DNDEBUG', p + '.c', '-o', p], check=True)
        r = subprocess.run([p, '1000', '100000'], capture_output=True, text=True, check=True).stdout.split(); print('加減算の回数/操作', n, '外して解放＋足す', r[2], '移すだけ', r[3])
REPS, OPS = (15, 2000000) if N <= 1000 else (9, 1000000)
if 'LINE' in globals(): REPS = 41 if N <= 1000 else 21
with tempfile.TemporaryDirectory() as t:
    if N == 0: count_ops(); raise SystemExit
    X = {}
    for i, (n, s, fl) in enumerate(VERS):
        p = f'{t}/{i}'; pathlib.Path(p + '.c').write_text(s); subprocess.run(['gcc-14', '-std=gnu17', '-O2', '-w', '-DNDEBUG', *fl, p + '.c', '-o', p], check=True); X[n] = p
    R = {k: [] for k in X}
    for _ in range(REPS):
        for k, p in X.items(): R[k].append([float(x) for x in subprocess.run(['taskset', '-c', os.environ.get('CPU', '0'), p, str(N), str(OPS)], capture_output=True, text=True, check=True).stdout.split()])
    assert len({r[6] for v in R.values() for r in v}) == 1
    out = '\t'.join([f'{N}個', *COLS]) + '\n' + ''.join('\t'.join([k, *(f'{st.median(c):.2f} [{min(c):.2f}-{max(c):.2f}]' for c in list(zip(*v))[:6])]) + '\n' for k, v in R.items())
    if 'LINE' in globals():    # 線はC版の中央値の1.2倍。中央値の比の95%の幅（組のまま再標本化）が線をまたげば「決まらない」
        import random; rnd = random.Random(2480)
        def verdict(k, c):
            pr = [(a[c], b[c]) for a, b in zip(R[k], R['C版'])]; q = lambda z: st.median(x for x, _ in z) / st.median(y for _, y in z)
            bs = sorted(q(rnd.choices(pr, k=len(pr))) for _ in range(4000)); lo, hi = bs[100], bs[3899]
            return f"{q(pr):.2f} [{lo:.2f}-{hi:.2f}] " + ('以内' if hi <= LINE else '超過' if lo > LINE else '決まらない')
        out += 'C版に対する比\n' + ''.join('\t'.join([k, *(verdict(k, c) for c in range(6))]) + '\n' for k in list(R)[1:])
    pathlib.Path(OUT).write_text(out); print(out)
