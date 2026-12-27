/* G4 for `run`, and the contracts of new_items and new_heads, for every size.
   read_all and write_all are replaced (goto-instrument) by bodies that may return anything; they get
   the pointers but never call malloc or free (see the source), which is what this check assumes. */
#include "../shelf.c"
void main_run(void) {
    size_t n, cap; uint8_t in[1], out[1]; size_t used;
    __CPROVER_assume(n <= (size_t)1 << 62 && cap <= (size_t)1 << 62);
    int code = run(in, n, out, cap, &used);
    __CPROVER_assert(code != 3 || used == 0, "3 means used is 0");
}
void main_new(void) {
    size_t most, i;
    __CPROVER_assume(most >= 1 && most <= ((size_t)1 << 62) / 3 + 1 && i < most);
    struct item *p = new_items(most);
    size_t *q = new_heads(most);
    if (p) { __CPROVER_assert(__CPROVER_w_ok(&p[i], sizeof *p) , "items valid"); __CPROVER_assert(__CPROVER_OBJECT_SIZE(p) == most * sizeof *p, "items size"); }
    if (q) { __CPROVER_assert(__CPROVER_w_ok(&q[i], sizeof *q) && q[i] == 0, "heads valid and 0"); }
    free(p); free(q);
}
