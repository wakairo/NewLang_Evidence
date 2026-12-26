/* 候補（#2545）の記憶を1つ使い回し、問いごとに記憶なしの答えと比べる。前の問いに小さい変更を1つだけ加えて続ける。
 * gcc -O2 -Iコンパイラの元/src remember.c コンパイラの元/src/linear_facts.c -o remember; ./remember 開始 終了 */
#include "linear_facts.h"
#include <stdio.h>
#include <stdlib.h>
static NLWide top(const void *a, size_t i) { return ((const NLWide *)a)[i]; }
static unsigned long long s;
static unsigned rnd(unsigned n) { s = s * 6364136223846793005ULL + 1442695040888963407ULL; return (unsigned)(s >> 33) % n; }
static NLLinearForm form(size_t atoms, unsigned want, NLWide big)
{
    NLLinearForm o = {0};
    for (size_t a = 0; a < atoms && o.count < want; ++a) if (rnd((unsigned)atoms) < want) {
        o.terms[o.count].atom = a; o.terms[o.count++].factor = (rnd(2) ? 1 : -1) * (NLWide)(1 + rnd(2)) * (rnd(9) ? 1 : big); }
    o.constant = (NLWide)((int)rnd(9) - 4) * (rnd(9) ? 1 : big); return o;
}
int main(int c, char **v)
{
    long bad[3] = {0}, asks = 0, yes = 0, changed = 0; (void)c;
    for (long i = atol(v[1]); i < atol(v[2]); ++i) {
        s = (unsigned long long)i * 2654435761u + 7; for (int k = 0; k < 4; ++k) rnd(2);
        NLLinearMemory mem = {0}; const NLWide big = (NLWide)1 << (rnd(2) ? 64 : 70);
        size_t atoms = 4 + rnd(5), n = 8 + rnd(12); NLWide m[9]; NLLinearFact f[20] = {0}; NLLinearForm g = form(atoms, 1 + rnd(3), big);
        for (size_t k = 0; k < 9; ++k) m[k] = rnd(2) ? 255 : 65535;
        for (size_t k = 0; k < n; ++k) f[k].form = form(atoms, 1 + rnd(3), big);
        bool last[3] = {0};
        for (int step = 0; step < 24; ++step) {
            for (size_t k = 0; k < n; ++k) f[k].next = k + 1 < n ? &f[k + 1] : NULL;
            const bool a[3] = {nl_linear_proves(f, &g, top, m, &mem), nl_linear_agreed(f, &g, top, m, &mem), nl_linear_contradicts(f, top, m, &mem)};
            const bool b[3] = {nl_linear_proves(f, &g, top, m, NULL), nl_linear_agreed(f, &g, top, m, NULL), nl_linear_contradicts(f, top, m, NULL)};
            for (int k = 0; k < 3; ++k) { ++asks; yes += b[k]; changed += step && b[k] != last[k]; last[k] = b[k]; if (a[k] != b[k] && !bad[k]++) printf("!!! 種%ld 手順%d 種類%d 記憶%d 正解%d\n", i, step, k, a[k], b[k]); }
            static NLLinearFact kf; static NLLinearForm kg; static NLWide km; static size_t kx; static int undo;
            if (step % 2 && undo) { /* 元へ戻す：同じ問いがもう一度出る */
                if (undo == 1) f[kx] = kf; else if (undo == 2) g = kg; else if (undo == 3) m[kx] = km; else { NLLinearForm t = f[kx].form; f[kx].form = f[kx + 1].form; f[kx + 1].form = t; } undo = 0;
            } else switch (rnd(6)) {
                case 0: undo = 1; kx = rnd((unsigned)n); kf = f[kx]; f[kx].form = form(atoms, 1 + rnd(3), big); break;
                case 1: undo = 2; kg = g; g.constant += rnd(2) ? 1 : big; break;
                case 2: undo = 3; kx = rnd((unsigned)atoms); km = m[kx]; m[kx] = m[kx] == 255 ? 3 : 255; break;
                case 3: undo = 4; kx = rnd((unsigned)n - 1); { NLLinearForm t = f[kx].form; f[kx].form = f[kx + 1].form; f[kx + 1].form = t; } break;
                case 4: undo = 1; kx = rnd((unsigned)n); kf = f[kx]; f[kx].unequal = !f[kx].unequal; break;
                default: undo = 1; kx = rnd((unsigned)n); kf = f[kx]; f[kx].form.constant += rnd(2) ? 1 : big; }
        }
        nl_linear_forget(&mem);
    }
    printf("%s〜%s：問い%ld、はい%ld、前の手順と答えが変わった%ld、違い proves%ld agreed%ld contradicts%ld\n", v[1], v[2], asks, yes, changed, bad[0], bad[1], bad[2]);
    return 0;
}
