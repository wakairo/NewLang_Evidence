#include "linear_facts.h"
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
extern size_t n256, n20000, n2000000;
#define G(n) bool p##n(const NLLinearFact *, const NLLinearForm *, NLLinearMaximum, const void *); \
    bool a##n(const NLLinearFact *, const NLLinearForm *, NLLinearMaximum, const void *); bool c##n(const NLLinearFact *, NLLinearMaximum, const void *);
G(256) G(20000) G(2000000)
static uint64_t x = 1;
static unsigned r(unsigned n) { x ^= x << 13; x ^= x >> 7; x ^= x << 17; return (unsigned)(x >> 20) % n; }
static NLWide top(const void *a, size_t i) { return ((const uint64_t *)a)[i]; }
static NLLinearForm form(unsigned atoms)
{
    NLLinearForm f = {.constant = (NLWide)r(25) - 12};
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
    static const char *const name[] = {"proves", "agreed", "contradicts"};
    /* [entry][0 at 256, 1 at 20000][the smaller limit was not met / said false / said true][wrong] */
    long t[3][2][3][2] = {{{{0}}}};
    for (long i = 0; i < count; ++i) {
        const unsigned atoms = 3 + r(8), n = 3 + r(22);
        uint64_t maxima[12];
        for (unsigned k = 0; k < 12; ++k) maxima[k] = r(3) ? UINT64_MAX : 255;
        NLLinearFact f[32];
        for (unsigned k = 0; k < n; ++k) f[k] = (NLLinearFact){k + 1 < n ? &f[k + 1] : NULL, form(atoms), !r(12)};
        const NLLinearForm goal = form(atoms);
        for (int e = 0; e < 3; ++e) {
#define ASK(m) (e == 0 ? p##m(f, &goal, top, maxima) : e == 1 ? a##m(f, &goal, top, maxima) : c##m(f, top, maxima))
            const bool s = ASK(256); const size_t ns = n256;
            const bool m = ASK(20000); const size_t nm = n20000;
            const bool l = nm == 20000 ? ASK(2000000) : m;
            ++t[e][0][ns != 256 ? 0 : 1 + s][s != m];
            ++t[e][1][nm != 20000 ? 0 : 1 + m][m != l];
        }
    }
    puts("entry | limit | not met: same, other | met, said false: same, other | met, said true: same, other");
    for (int e = 0; e < 3; ++e)
        for (int k = 0; k < 2; ++k)
            printf("%s | %s | %ld %ld | %ld %ld | %ld %ld\n", name[e], k ? "20000 against 2000000" : "256 against 20000",
                   t[e][k][0][0], t[e][k][0][1], t[e][k][1][0], t[e][k][1][1], t[e][k][2][0], t[e][k][2][1]);
}
