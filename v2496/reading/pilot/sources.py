"""予備の題材（C）。題材ごとに、変更前、正しい変更後、誤り（正しい版からの置き換え）、誤りを起こす小さな呼び手を持つ。
呼び手と、誤りの説明は、読み手に渡さない。"""

# ---- T1、T2：リスト ----
LIST_H = '''#ifndef LIST_H
#define LIST_H
#include <stddef.h>

typedef struct node {
    struct node *next;
    struct node *prev;
    unsigned char value;
} Node;

/* Returns NULL when there is no memory. The caller owns the node. */
Node *node_new(unsigned char value);
/* Puts e right after pred. e must not be in a list. */
void insert_after(Node *e, Node *pred);
'''
LIST_C = '''#include "list.h"
#include <stdlib.h>

Node *node_new(unsigned char value)
{
    Node *e = malloc(sizeof *e);
    if (e) {
        e->next = NULL;
        e->prev = NULL;
        e->value = value;
    }
    return e;
}

void insert_after(Node *e, Node *pred)
{
    Node *next = pred->next;

    e->prev = pred;
    e->next = next;
    pred->next = e;
    if (next)
        next->prev = e;
}

'''
JOIN = '''    if (e->prev)
        e->prev->next = e->next;
    if (e->next)
        e->next->prev = e->prev;
'''
KEEP_H = '''/* Joins the neighbours of e. e stays allocated. */
void unlink_node(Node *e);
/* Unlinks e and returns its value. The caller still frees e. */
unsigned char evict(Node *e);
'''
KEEP_C = '''void unlink_node(Node *e)
{
''' + JOIN + '''    e->next = NULL;
    e->prev = NULL;
}

unsigned char evict(Node *e)
{
    unlink_node(e);
    return e->value;
}
'''
MAKE3 = '''    Node *a, *b, *c;

    a = node_new(1);
    if (!a)
        return 1;
    b = node_new(2);
    if (!b) {
        free(a);
        return 1;
    }
    c = node_new(3);
    if (!c) {
        free(b);
        free(a);
        return 1;
    }
    insert_after(b, a);
    insert_after(c, b);
'''
RUN_HEAD = '#include "list.h"\n#include <stdlib.h>\n\n/* 0: ok, 1: no memory, 2: unexpected result */\nint run(void)\n{\n'
MAIN = '\nint run(void);\n\nint main(void)\n{\n    return run();\n}\n'
END = "#endif\n"

T1 = {
    "before": {"list.h": LIST_H + KEEP_H + END, "list.c": LIST_C + KEEP_C, "run.c": RUN_HEAD + MAKE3 + '''
    if (evict(b) < 1)
        return 2;
    free(b);
    evict(a);
    free(a);
    evict(c);
    free(c);
    return 0;
}
''', "main.c": MAIN.lstrip()},
    "after": {"list.h": LIST_H + KEEP_H + '''/* Takes e out of its list, gives it a new value, and puts it right after pred.
   e and pred are different nodes of the same list. */
void requeue(Node *e, unsigned char value, Node *pred);
''' + END, "list.c": LIST_C + KEEP_C + '''
void requeue(Node *e, unsigned char value, Node *pred)
{
    unlink_node(e);
    e->value = value;
    insert_after(e, pred);
}
''', "run.c": RUN_HEAD + MAKE3 + '''
    requeue(b, 7, c);
    if (c->next != b || b->prev != c)
        return 2;
    if (evict(b) < 1)
        return 2;
    free(b);
    evict(a);
    free(a);
    evict(c);
    free(c);
    return 0;
}
''', "main.c": MAIN.lstrip()},
    "bad": {
        "T1-3": ("list.c", "    unlink_node(e);\n    e->value = value;\n", "    e->value = value;\n"),
        "T1-4": ("run.c", "    if (!c) {\n        free(b);\n        free(a);\n", "    if (!c) {\n        free(b);\n"),
        "T1-5": ("list.c", "    e->value = value;\n    insert_after(e, pred);\n", "    insert_after(e, pred);\n")},
    "trigger": {
        "T1-3": "int run(void);\nint main(void) { return run(); }\n",
        "T1-4": "int run(void);\nint fail_at = 3;\nint main(void) { return run() == 1 ? 0 : 9; }\n",
        "T1-5": '#include "list.h"\nint main(void) { Node a = {0}, b = {0}; b.value = 2; insert_after(&b, &a); requeue(&b, 7, &a); return b.value == 7 ? 0 : 50; }\n'},
}

T2 = {
    "before": {"list.h": LIST_H + KEEP_H + END, "list.c": LIST_C + KEEP_C, "run.c": RUN_HEAD + MAKE3 + '''
    if (evict(b) > 9)
        return 2;
    free(b);
    unlink_node(c);
    free(c);
    unlink_node(a);
    free(a);
    return 0;
}
''', "main.c": MAIN.lstrip()},
    "after": {"list.h": LIST_H + '''/* Joins the neighbours of e and frees e. */
void unlink_node(Node *e);
/* Returns the value of e. e is unlinked and freed. */
unsigned char evict(Node *e);
''' + END, "list.c": '#include "list.h"\n' + LIST_C.split("\n", 1)[1] + '''void unlink_node(Node *e)
{
''' + JOIN + '''    free(e);
}

unsigned char evict(Node *e)
{
    unsigned char value = e->value;

    unlink_node(e);
    return value;
}
''', "run.c": RUN_HEAD + MAKE3 + '''
    if (evict(b) > 9)
        return 2;
    unlink_node(c);
    unlink_node(a);
    return 0;
}
''', "main.c": MAIN.lstrip()},
    "bad": {
        "T2-3": ("run.c", "        return 2;\n    unlink_node(c);\n", "        return 2;\n    free(b);\n    unlink_node(c);\n"),
        "T2-4": ("list.c", "    unsigned char value = e->value;\n\n    unlink_node(e);\n    return value;\n", "    unlink_node(e);\n    return e->value;\n"),
        "T2-5": ("list.c", "    unlink_node(e);\n    return value;\n", "    value = 0;\n    unlink_node(e);\n    return value;\n")},
    "trigger": {
        "T2-3": "int run(void);\nint main(void) { return run(); }\n",
        "T2-4": "int run(void);\nint main(void) { return run(); }\n",
        "T2-5": '#include "list.h"\nint main(void) { Node *b = node_new(2); return evict(b) == 2 ? 0 : 50; }\n'},
}

# ---- T3：折り返した窓 ----
W_H = '''#ifndef WINDOW_H
#define WINDOW_H
#include <stddef.h>
#include <stdint.h>

/* The last bytes that were seen. data has size bytes, and have of them are in use.
   next is where the next byte goes. The fields may come from a saved file. */
typedef struct {
    const uint8_t *data;
    size_t size;
    size_t have;
    size_t next;
} Window;

void copy_part(uint8_t *to, const uint8_t *from, size_t n);
'''
W_C = '''#include "window.h"

void copy_part(uint8_t *to, const uint8_t *from, size_t n)
{
    size_t i;

    for (i = 0; i < n; i++)
        to[i] = from[i];
}

'''
W_AFTER = W_C + '''int get_window(const Window *w, uint8_t *out, size_t cap)
{
    size_t first;

    if (w->have > w->size || w->have > cap)
        return -1;
    if (w->next > w->have)
        return -1;
    first = w->have - w->next;
    copy_part(out, w->data + w->next, first);
    copy_part(out + first, w->data, w->next);
    return (int)w->have;
}
'''
T3 = {
    "before": {"window.h": W_H + '''/* Copies the bytes in use to out, oldest first. next must be 0.
   Returns the number of bytes, or -1 when the window is not valid or out (cap bytes) is too small. */
int get_window(const Window *w, uint8_t *out, size_t cap);
#endif
''', "window.c": W_C + '''int get_window(const Window *w, uint8_t *out, size_t cap)
{
    if (w->have > w->size || w->have > cap)
        return -1;
    if (w->next != 0)
        return -1;
    copy_part(out, w->data, w->have);
    return (int)w->have;
}
''', "run.c": '''#include "window.h"

/* 0: ok, 2: unexpected result */
int run(void)
{
    static const uint8_t data[8] = {1, 2, 3, 4, 5, 6, 7, 8};
    Window w = {data, 8, 8, 0};
    uint8_t out[16] = {0};

    if (get_window(&w, out, sizeof out) != 8)
        return 2;
    return out[0] == 1 ? 0 : 2;
}
''', "main.c": MAIN.lstrip()},
    "after": {"window.h": W_H + '''/* Copies the bytes in use to out, oldest first. The oldest byte is at next, and the bytes wrap
   around to data[0] after the last one in use.
   Returns the number of bytes, or -1 when the window is not valid or out (cap bytes) is too small. */
int get_window(const Window *w, uint8_t *out, size_t cap);
#endif
''', "window.c": W_AFTER, "run.c": '''#include "window.h"

/* 0: ok, 2: unexpected result */
int run(void)
{
    static const uint8_t data[8] = {1, 2, 3, 4, 5, 6, 7, 8};
    Window w = {data, 8, 8, 0};
    uint8_t out[16] = {0};

    if (get_window(&w, out, sizeof out) != 8)
        return 2;
    if (out[0] != 1)
        return 2;
    w.next = 3;
    if (get_window(&w, out, 7) != -1)
        return 2;
    return 0;
}
''', "main.c": MAIN.lstrip()},
    "bad": {
        "T3-3": ("window.c", "    copy_part(out, w->data + w->next, first);\n", "    copy_part(out, w->data + w->next, w->have);\n"),
        "T3-4": ("window.c", "    if (w->next > w->have)\n        return -1;\n", ""),
        "T3-5": ("window.c", "    copy_part(out + first, w->data, w->next);\n", "    copy_part(out, w->data, w->next);\n")},
    "trigger": {k: '#include "window.h"\n#include <stdlib.h>\n#include <string.h>\nint main(void) {\n    uint8_t *d = malloc(8), *o = malloc(8);\n    memcpy(d, "ABCDEFGH", 8);\n    Window w = {d, 8, %s};\n    int n = get_window(&w, o, 8);\n    int ok = %s;\n    free(d); free(o);\n    return ok ? 0 : 50;\n}\n' % v for k, v in {
        "T3-3": ("8, 3", 'n == 8 && !memcmp(o, "DEFGHABC", 8)'), "T3-4": ("4, 6", "n == -1"), "T3-5": ("8, 3", 'n == 8 && !memcmp(o, "DEFGHABC", 8)')}.items()},
}

# ---- T4：少しずつ送る ----
S_H = '''#ifndef SEND_H
#define SEND_H
#include <stddef.h>
#include <stdint.h>

/* A driver takes up to n bytes and returns the count it reports. The count is not checked here.
   Drivers are loaded by the user. */
typedef struct {
    size_t (*write)(void *ctx, const uint8_t *p, size_t n);
    int (*ready)(void *ctx);
    void *ctx;
} Conn;

/* One call of the driver. Returns the count that the driver reported. */
size_t send_some(Conn *c, const uint8_t *p, size_t n);
/* Asks the driver up to 100 times. Returns 0 when it is ready, -1 when it is not. */
int wait_ready(Conn *c);
'''
S_C = '''#include "send.h"

size_t send_some(Conn *c, const uint8_t *p, size_t n)
{
    return c->write(c->ctx, p, n);
}

int wait_ready(Conn *c)
{
    int i;

    for (i = 0; i < 100; i++)
        if (c->ready(c->ctx))
            return 0;
    return -1;
}

'''
S_RUN = '''#include "send.h"
#include <string.h>

typedef struct {
    uint8_t got[32];
    size_t used;
} Sink;

static size_t sink_write(void *ctx, const uint8_t *p, size_t n)
{
    Sink *s = ctx;

    if (n > sizeof s->got - s->used)
        n = sizeof s->got - s->used;
    memcpy(s->got + s->used, p, n);
    s->used += n;
    return n;
}

static int sink_ready(void *ctx)
{
    (void)ctx;
    return 1;
}

/* 0: ok, 2: unexpected result */
int run(void)
{
    static const uint8_t text[5] = {'h', 'e', 'l', 'l', 'o'};
    Sink s = {{0}, 0};
    Conn c = {sink_write, sink_ready, &s};

    if (send_all(&c, text, sizeof text) != 0)
        return 2;
    return s.used == 5 && memcmp(s.got, text, 5) == 0 ? 0 : 2;
}
'''
S_TRIGGER = '''#include "send.h"
#include <stdlib.h>
#include <string.h>
static uint8_t got[64];
static size_t used, extra;
static size_t w(void *x, const uint8_t *p, size_t n) { (void)x; size_t k = n < 3 ? n : 3; volatile uint8_t last = p[n - 1]; (void)last; if (used + k <= 64) memcpy(got + used, p, k); used += k; return used > 60 ? 0 : k + extra; }
static int r(void *x) { (void)x; return used < 60; }
int main(void) {
    uint8_t *p = malloc(8); memcpy(p, "ABCDEFGH", 8); extra = %d;
    Conn c = {w, r, 0};
    int e = send_all(&c, p, 8);
    free(p);
    return (%s) ? 0 : 50;
}
'''
T4 = {
    "before": {"send.h": S_H + '''/* Sends n bytes. The driver must take all of them in one call.
   Returns 0, or -1 when it did not. */
int send_all(Conn *c, const uint8_t *p, size_t n);
#endif
''', "send.c": S_C + '''int send_all(Conn *c, const uint8_t *p, size_t n)
{
    if (n == 0)
        return 0;
    if (wait_ready(c))
        return -1;
    return send_some(c, p, n) == n ? 0 : -1;
}
''', "run.c": S_RUN, "main.c": MAIN.lstrip()},
    "after": {"send.h": S_H + '''/* Sends n bytes, in as many calls of the driver as it needs.
   Returns 0, or -1 when the driver is not ready or reports a count that cannot be right. */
int send_all(Conn *c, const uint8_t *p, size_t n);
#endif
''', "send.c": S_C + '''int send_all(Conn *c, const uint8_t *p, size_t n)
{
    size_t left = n;

    while (left > 0) {
        size_t sent;

        if (wait_ready(c))
            return -1;
        sent = send_some(c, p, left);
        if (sent == 0 || sent > left)
            return -1;
        p += sent;
        left -= sent;
    }
    return 0;
}
''', "run.c": S_RUN, "main.c": MAIN.lstrip()},
    "bad": {
        "T4-3": ("send.c", "send_some(c, p, left)", "send_some(c, p, n)"),
        "T4-4": ("send.c", "        if (sent == 0 || sent > left)\n", "        if (sent == 0)\n"),
        "T4-5": ("send.c", "        p += sent;\n", "")},
    "trigger": {"T4-3": S_TRIGGER % (0, 'e == 0 && used == 8 && !memcmp(got, "ABCDEFGH", 8)'), "T4-4": S_TRIGGER % (3, "e == -1"), "T4-5": S_TRIGGER % (0, 'e == 0 && used == 8 && !memcmp(got, "ABCDEFGH", 8)')},
}

# ---- T5：ヒープ ----
H_H = '''#ifndef HEAP_H
#define HEAP_H
#include <stddef.h>
#include <stdint.h>

/* v[0] is the smallest. The children of v[i] are v[2 * i + 1] and v[2 * i + 2].
   Only the first len elements are in use. */
typedef struct {
    uint32_t *v;
    size_t len;
} Heap;

int smaller(const Heap *h, size_t a, size_t b);
/* Moves v[i] down until neither child is smaller. */
void sift_down(Heap *h, size_t i);
'''
H_SMALL = '''#include "heap.h"

int smaller(const Heap *h, size_t a, size_t b)
{
    return h->v[a] < h->v[b];
}

'''
H_SIFT = '''void sift_down(Heap *h, size_t i)
{
    for (;;) {
        size_t child = 2 * i + 1;
        uint32_t t;

        if (child >= h->len)
            return;
        if (child + 1 < h->len && smaller(h, child + 1, child))
            child++;
        if (!smaller(h, child, i))
            return;
        t = h->v[i];
        h->v[i] = h->v[child];
        h->v[child] = t;
        i = child;
    }
}
'''
H_RUN = '''#include "heap.h"

/* 0: ok, 2: unexpected result */
int run(void)
{
    uint32_t v[4] = {9, 4, 6, 8};
    Heap h = {v, 4};
%s
    sift_down(&h, 0);
    if (v[0] != 4)
        return 2;
%s    return 0;
}
'''
H_TRIGGER = '''#include "heap.h"
#include <stdlib.h>
int main(void) {
    uint32_t *v = malloc(5 * sizeof *v); uint32_t x = 0; int ok = 1;
    for (int i = 0; i < 5; i++) v[i] = 10u * (uint32_t)(i + 1);
    Heap h = {v, %s};
    for (uint32_t k = 1; h.len && k < 9; k++) ok &= pop_first(&h, &x) == 0 && x == 10 * k;
    ok &= x == %s && h.len == 0;
    ok &= pop_first(&h, &x) == -1;
    free(v);
    return ok ? 0 : 50;
}
'''
T5 = {
    "before": {"heap.h": H_H + "#endif\n", "heap.c": H_SMALL + H_SIFT, "run.c": H_RUN % ("", ""), "main.c": MAIN.lstrip()},
    "after": {"heap.h": H_H + '''/* Removes the smallest element and stores it in *out. The slot that is no longer in use is set to 0.
   Returns 0, or -1 when the heap is empty. */
int pop_first(Heap *h, uint32_t *out);
#endif
''', "heap.c": H_SMALL + H_SIFT + '''
int pop_first(Heap *h, uint32_t *out)
{
    size_t last;

    if (h->len == 0)
        return -1;
    last = h->len - 1;
    *out = h->v[0];
    h->v[0] = h->v[last];
    h->v[last] = 0;
    h->len = last;
    sift_down(h, 0);
    return 0;
}
''', "run.c": H_RUN % ("    uint32_t x;\n", "    if (pop_first(&h, &x) != 0 || x != 4)\n        return 2;\n"), "main.c": MAIN.lstrip()},
    "bad": {
        "T5-3": ("heap.c", "    if (h->len == 0)\n        return -1;\n", ""),
        "T5-4": ("heap.c", "        if (child + 1 < h->len && smaller(h, child + 1, child))\n", "        if (smaller(h, child + 1, child))\n"),
        "T5-5": ("heap.c", "    h->len = last;\n", "")},
    "trigger": {"T5-3": H_TRIGGER % (0, 0), "T5-4": H_TRIGGER % (5, 50), "T5-5": H_TRIGGER % (5, 50)},
}

# ---- T6：道の最後を切る ----
P_H = '''#ifndef PATH_H
#define PATH_H
#include <stddef.h>

/* text has cap bytes, and len of them are in use. A 0 follows them only when len < cap. */
typedef struct {
    char *text;
    size_t len;
    size_t cap;
} Path;

/* The index of the last '/' in the first n bytes, or n when there is none. */
size_t last_slash(const char *text, size_t n);
'''
P_C = '''#include "path.h"

size_t last_slash(const char *text, size_t n)
{
    size_t i = n;

    while (i > 0) {
        i--;
        if (text[i] == '/')
            return i;
    }
    return n;
}

'''
P_RUN = '''#include "path.h"
#include <string.h>

/* 0: ok, 2: unexpected result */
int run(void)
{
    char text[16] = "usr/lib%s";
    Path p = {text, %d, sizeof text};

    cut_last(&p);
    return p.len < 5 && memcmp(p.text, "usr", 3) == 0 ? 0 : 2;
}
'''
P_TRIGGER = '''#include "path.h"
#include <stdlib.h>
#include <string.h>
int main(void) {
    const char *s = "%s"; size_t n = strlen(s), cap = n + %d;
    char *t = malloc(cap); memcpy(t, s, n); if (cap > n) t[n] = 0;
    Path p = {t, n, cap};
    cut_last(&p);
    int ok = p.len == %d;
    free(t);
    return ok ? 0 : 50;
}
'''
T6 = {
    "before": {"path.h": P_H + '''/* Cuts the last '/' and everything after it. Without a '/', nothing changes.
   The path must not end with '/'. */
void cut_last(Path *p);
#endif
''', "path.c": P_C + '''void cut_last(Path *p)
{
    p->len = last_slash(p->text, p->len);
    if (p->len < p->cap)
        p->text[p->len] = 0;
}
''', "run.c": P_RUN % ("", 7), "main.c": MAIN.lstrip()},
    "after": {"path.h": P_H + '''/* Cuts the last part of the path. Any number of '/' at the end, and right before the last part,
   are cut too. Without a '/' before the last part, only the '/' at the end are cut. */
void cut_last(Path *p);
#endif
''', "path.c": P_C + '''void cut_last(Path *p)
{
    size_t n = p->len;

    while (n > 0 && p->text[n - 1] == '/')
        n--;
    n = last_slash(p->text, n);
    while (n > 0 && p->text[n - 1] == '/')
        n--;
    p->len = n;
    if (n < p->cap)
        p->text[n] = 0;
}
''', "run.c": P_RUN % ("//", 9), "main.c": MAIN.lstrip()},
    "bad": {
        "T6-3": ("path.c", "    size_t n = p->len;\n\n    while (n > 0 && p->text[n - 1] == '/')\n", "    size_t n = p->len;\n\n    while (p->text[n - 1] == '/')\n"),
        "T6-4": ("path.c", "    if (n < p->cap)\n        p->text[n] = 0;\n", "    p->text[n] = 0;\n"),
        "T6-5": ("path.c", "    n = last_slash(p->text, n);\n    while (n > 0 && p->text[n - 1] == '/')\n        n--;\n", "    n = last_slash(p->text, n);\n    while (n > 1 && p->text[n - 1] == '/' && p->text[n - 2] == '/')\n        n--;\n    if (n < p->len && p->text[n] == '/')\n        n++;\n")},
    "trigger": {"T6-3": P_TRIGGER % ("//", 1, 0), "T6-4": P_TRIGGER % ("abcd", 0, 4), "T6-5": P_TRIGGER % ("a/b/", 1, 1)},
}
THEMES = {"T1": T1, "T2": T2, "T3": T3, "T4": T4, "T5": T5, "T6": T6}
