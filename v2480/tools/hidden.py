"""中身を隠したC版を c/ から作り、基本例と変更1の例で確かめ、基本17件の誤りを静的解析にかける。
python3 -I hidden.py ROOT OUT.tsv   List の確保が1回増えるので、確保の番号を1つずらして trace を照合する。"""
import concurrent.futures as cf, json, os, pathlib, re, subprocess, sys, tempfile
R, OUT = map(pathlib.Path, sys.argv[1:])
def sub(t, *ps):
    for a, b in ps: assert t.count(a) == 1, (t.count(a), a); t = t.replace(a, b)
    return t
rd = lambda p: (R / p).read_text()
STRUCTS = re.search(r'typedef struct node \{.*?\} Node;\n', rd('c/list.h'), re.S)[0]
LISTT = re.search(r'/\* Start with.*?\} List;\n', rd('c/list.h'), re.S)[0]
H = sub(rd('c/list.h'), (STRUCTS, 'typedef struct node Node;\n'), (LISTT, '''typedef struct list List;

/* Returns an empty list, or NULL if allocation fails. */
List *list_new(void);
/* Frees every node and the list itself. */
void list_free(List *list);
/* Walking. Each returns NULL past the end. */
const Node *list_first(const List *list);
const Node *list_last(const List *list);
const Node *list_next(const Node *node);
const Node *list_prev(const Node *node);
unsigned char list_key(const Node *node);
'''))
L = sub(rd('c/list.c'), ('#include <stdlib.h>\n', '#include <stdlib.h>\n\nstruct node {\n    Node *next;\n    Node *prev;\n    unsigned char key;\n};\n\nstruct list {\n    Node *head;\n    Node *tail;\n};\n')) + '''
List *list_new(void)
{
    List *list = malloc(sizeof *list);
    if (list)
        *list = (List){NULL, NULL};
    return list;
}

void list_free(List *list)
{
    list_clear(list);
    free(list);
}

const Node *list_first(const List *list)
{
    return list->head;
}

const Node *list_last(const List *list)
{
    return list->tail;
}

const Node *list_next(const Node *node)
{
    return node->next;
}

const Node *list_prev(const Node *node)
{
    return node->prev;
}

unsigned char list_key(const Node *node)
{
    return node->key;
}
'''
def app(t):
    t = t.replace('node = list->head; node; node = node->next', 'node = list_first(list); node; node = list_next(node)').replace('node = list->tail; node; node = node->prev', 'node = list_last(list); node; node = list_prev(node)')
    t = t.replace('printf(" %d", node->key)', 'printf(" %d", list_key(node))').replace('&list', 'list')
    return sub(t, ('    List list = {NULL, NULL};\n', '    List *list = list_new();\n    if (!list)\n        return;\n'), ('    }\n    list_clear(list);\n}\n', '    }\n    list_free(list);\n}\n'))
A = app(rd('c/app.c'))
OLD = re.search(r'/\* Removes the first node with the largest.*?\n}\n', rd('changes/change1/app.c'), re.S)[0]
NEW = '''/* Removes the first node with the largest key. Returns that key, or -1 if the list is empty. */
static int remove_largest(List *list)
{
    const Node *largest = list_first(list);
    for (const Node *node = largest; node; node = list_next(node))
        if (list_key(node) > list_key(largest))
            largest = node;
    if (!largest)
        return -1;
    int key = list_key(largest);
    list_remove(list, list_find(list, (unsigned char)key));
    return key;
}
'''
A1 = app(rd('changes/change1/app.c').replace(OLD, NEW))
for d, a in (('c-hidden', A), ('c-hidden/change1', A1)):
    (R / d).mkdir(exist_ok=True)
    for n, t in (('list.h', H), ('list.c', L), ('app.c', a)): (R / d / n).write_text(t)
ns = {'__name__': 'x'}; src = rd('tools/faults.py'); exec(src[src.index('D = {}'):src.index('for i, (file')], ns)
FA = {i: v for i, v in ns['D'].items() if i[0] not in 'XG'}
def files(i=None):
    F = {'list.h': H, 'list.c': L, 'app.c': A}
    if i:
        f, a, b = FA[i]
        if f == 'app.c': a, b = (x.replace('&list', 'list') for x in (a, b))
        if i == 'U3': b = b.replace('node->key', 'list_key(node)')
        if i == 'L2': a = '    }\n    list_free(list);\n}\n'
        F[f] = sub(F[f], (a, b))
    return F
def sh(c, **k): return subprocess.run(list(map(str, c)), capture_output=True, text=True, timeout=60, **k)
def positive(job):
    F, kind = job; n = 0
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t); [(t / k).write_text(v) for k, v in F.items()]
        b = sh(['gcc-14', '-std=c17', '-O2', '-Wall', '-Wextra', '-Wpedantic', '-Werror', t / 'list.c', t / 'app.c', R / 'c/trace.c', '-Wl,--wrap=malloc,--wrap=free', '-o', t / 'x']); assert b.returncode == 0, b.stderr
        for c in map(json.loads, open(R / f'cases-{kind}.jsonl')):
            p = sh([t / 'x'], input='\n'.join(o[0] + ' ' + o[1:] for o in c['ops']) + '\n', env=dict(os.environ, FAIL=','.join(str(i + 1) for i in c['fail'])))
            want = ['A1'] + [x[0] + str(int(x[1:]) + 1) for x in c['trace']] + ['F1']
            assert p.returncode == 0 and p.stdout.splitlines() == c['out'] and p.stderr.split() == want, (c['name'], p); n += 1
    return n
def static(i):
    G = lambda e: set(re.findall(r'\[-W(analyzer-[\w-]+|use-after-free)\]', e)); one, sep = set(), set()
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t); [(t / k).write_text(v) for k, v in files(i).items()]; (t / 'all.c').write_text('#include "list.c"\n#include "app.c"\n')
        for O_ in ('-O0', '-O2'):
            for N in ([], ['-DNDEBUG']):
                for f, s in ((['all.c'], one), (['list.c', 'app.c'], sep)):
                    for x in f:
                        r = sh(['gcc-14', '-std=c17', *N, O_, '-fanalyzer', '-c', t / x, '-o', '/dev/null']); assert r.returncode == 0, r.stderr; s |= G(r.stderr)
    return i or '正', ','.join(sorted(one)) or '-', ','.join(sorted(sep)) or '-'
with cf.ThreadPoolExecutor(4) as ex:
    P = [ex.submit(positive, (files(), 'core')), ex.submit(positive, ({**files(), 'app.c': A1}, 'change1'))]; S = list(ex.map(static, [None, *FA]))
    print('一致した例', [p.result() for p in P])
s = '版\tfanalyzer 1TU\tfanalyzer 別TU\n' + ''.join('\t'.join(r) + '\n' for r in S); OUT.write_text(s); print(s)
