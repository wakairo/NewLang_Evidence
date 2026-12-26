/* How often one part of the input alone changes the answer, on random fact lists.
 * gcc -O2 -I SRC differ.c SRC/linear_facts.c && ./a.out COUNT */
#include "linear_facts.h"
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
static uint64_t x = 1;
static unsigned r(unsigned n) { x ^= x << 13; x ^= x >> 7; x ^= x << 17; return (unsigned)(x >> 20) % n; }
static NLWide top(const void *a, size_t i) { return ((const uint64_t *)a)[i]; }
static NLLinearForm form(unsigned atoms)
{
    NLLinearForm f = {.constant = r(6) ? (NLWide)r(25) - 12 : (NLWide)r(600) - 300};
    const unsigned most = 1 + r(3);
    for (unsigned i = 0; i < atoms && f.count < most; ++i)
        if (r(atoms) < most) {
            const int k = (int)r(5) - 2;
            if (k) f.terms[f.count].atom = i, f.terms[f.count++].factor = k;
        }
    return f;
}
int main(int argc, char **argv)
{
    const long count = atol(argv[argc - 1]);
    long maximum = 0, entry = 0, order = 0, twice = 0, unequal = 0;
    for (long i = 0; i < count; ++i) {
        const unsigned atoms = 3 + r(6), n = 2 + r(14);
        uint64_t a[12], b[12];
        for (unsigned k = 0; k < 12; ++k) a[k] = b[k] = UINT64_MAX;
        b[r(atoms)] = 255;
        NLLinearFact f[33], g[33], h[33], e[33];
        unsigned m = 0;
        for (unsigned k = 0; k < n; ++k) f[k] = (NLLinearFact){k + 1 < n ? &f[k + 1] : NULL, form(atoms), !r(6)};
        for (unsigned k = 0; k < n; ++k) g[k] = (NLLinearFact){k + 1 < n ? &g[k + 1] : NULL, f[n - 1 - k].form, f[n - 1 - k].unequal};
        for (unsigned k = 0; k < 2 * n; ++k) h[k] = (NLLinearFact){k + 1 < 2 * n ? &h[k + 1] : NULL, f[k / 2].form, f[k / 2].unequal};
        for (unsigned k = 0; k < n; ++k) if (!f[k].unequal) e[m++] = (NLLinearFact){NULL, f[k].form, false};
        for (unsigned k = 0; k + 1 < m; ++k) e[k].next = &e[k + 1];
        const NLLinearForm goal = form(atoms);
        const bool p = nl_linear_proves(f, &goal, top, a);
        maximum += p != nl_linear_proves(f, &goal, top, b);
        entry += p != nl_linear_agreed(f, &goal, top, a);
        order += p != nl_linear_proves(g, &goal, top, a);
        twice += p != nl_linear_proves(h, &goal, top, a);
        unequal += p != nl_linear_proves(m ? e : NULL, &goal, top, a);
        unequal += nl_linear_agreed(f, &goal, top, a) != nl_linear_agreed(m ? e : NULL, &goal, top, a);
        unequal += nl_linear_contradicts(f, top, a) != nl_linear_contradicts(m ? e : NULL, top, a);
    }
    printf("%ld lists; the answer changes with: one maximum %ld, the entry (proves, agreed) %ld, the reverse order %ld, each fact twice %ld, without the unequal facts (three entries) %ld\n", count, maximum, entry, order, twice, unequal);
}
