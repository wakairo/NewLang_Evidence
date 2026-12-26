/* 小さい上限で先に試し、「はい」ならそのまま使う形が、最後まで探した答えと違う例を探す。
 * 使い方：limit 開始 終了 [上限]。build.sh を参照。候補でも linear_facts.c を替えて流せる。 */
#include "linear_facts.h"
#include <stdio.h>
#include <stdlib.h>
static size_t limit = 20000, spent;
#define MAX_COMBINATIONS_VALUE limit
#include "search.inc"
static NLWide top(const void *a, size_t i) { return ((const NLWide *)a)[i]; }
static unsigned long long s;
static unsigned rnd(unsigned n) { s = s * 6364136223846793005ULL + 1442695040888963407ULL; return (unsigned)(s >> 33) % n; }
static bool ask(int kind, const NLLinearFact *f, const NLLinearForm *g, const NLWide *m, size_t max)
{
    NLLinearFact used[8] = {0};
    Search q = {.facts = f, .maximum = top, .atoms = m, .used = kind == 1 ? used : NULL};
    limit = max;
    bool r = kind == 2 ? contradicts(&q) : proves(&q, g);
    spent = q.combinations;
    return r;
}
int main(int c, char **v)
{
    long bad[3][2] = {{0}}, yes[3] = {0}, cut = 0, bug = 0; size_t small = c > 3 ? strtoul(v[3], 0, 0) : 256;
    for (long i = atol(v[1]); i < atol(v[2]); ++i) {
        s = (unsigned long long)i * 2654435761u + 99; for (int k = 0; k < 4; ++k) rnd(2);
        size_t atoms = 3 + rnd(6), n = 4 + rnd(14); NLWide m[9]; NLLinearFact f[20] = {0}; NLLinearForm g = {0};
        for (size_t k = 0; k < atoms; ++k) m[k] = rnd(2) ? 255 : 65535;
        for (size_t k = 0; k <= n; ++k) {
            NLLinearForm *o = k == n ? &g : &f[k].form; unsigned want = 1 + rnd(3);
            for (size_t a = 0; a < atoms && o->count < want; ++a) if (rnd((unsigned)atoms) < want) {
                o->terms[o->count].atom = a; o->terms[o->count++].factor = (rnd(2) ? 1 : -1) * (int)(1 + rnd(2)); }
            o->constant = (int)rnd(9) - 4;
            if (k < n) f[k].next = k + 1 < n ? &f[k + 1] : NULL;
        }
        for (int kind = 0; kind < 3; ++kind) {
            bool full = ask(kind, f, &g, m, 20000); if (spent == 20000) ++cut;
            bool part = ask(kind, f, &g, m, small); yes[kind] += full;
            bool done = spent < small;
            if (part && !full) { if (!bad[kind][0]++) printf("例 種%ld 種類%d：上限%zuでは「はい」、最後まで探すと「いいえ」\n", i, kind, small); }
            if (done && part != full) ++bug;
        }
    }
    for (int k = 0; k < 3; ++k) printf("%s：はい%ld、上限の中の「はい」が誤り%ld\n", k == 0 ? "proves" : k == 1 ? "agreed" : "contradicts", yes[k], bad[k][0]);
    printf("回数が上限より少なく終わったのに違う：%ld、20000に達した：%ld\n", bug, cut);
}
