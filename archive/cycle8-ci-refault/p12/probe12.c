/* probe12 MODE N FILE.  MODE: alloc = the N-th allocation of the CHECK fails;
 * limit = no target may have more than N owners, all through the CHECK;
 * issue = the target is full only while the receipt is issued. */
#include "p1643.inc"
size_t t12_limit = SIZE_MAX;
static bool t12_verbose, t12_counting, t12_in_issue;
static size_t t12_n, t12_at, t12_hit, t12_issue_malloc, t12_refused;
static int t12_issue = -1;
void t12_log(const char *what, const void *t, size_t n);
void t12_log(const char *what, const void *t, size_t n)
{
    if (!strcmp(what, "refuse")) ++t12_refused;
    if (t12_verbose) fprintf(stderr, "  %s %p owners=%zu%s\n", what, t, n, t12_in_issue ? " (receipt)" : "");
}
void *__real_calloc(size_t, size_t);
void *__real_realloc(void *, size_t);
static bool t12_fail(void)
{
    if (!t12_counting) return false;
    ++t12_n;
    if (t12_n != t12_at) return false;
    ++t12_hit; t12_issue_malloc += t12_in_issue;
    return true;
}
void *__wrap_calloc(size_t a, size_t b) { return t12_fail() ? NULL : __real_calloc(a, b); }
void *__wrap_realloc(void *p, size_t b) { return t12_fail() ? NULL : __real_realloc(p, b); }
static NLCheckStatus t12_real(NLCheckedFragment *b, const NLCheckedFragment *c, NLCheckedNodeId i, const NLSemanticContext *w)
{ return __real_nl_control_quantity_return_receipt_issue(b, c, i, w); }
static bool t12_only_issue;
NLCheckStatus t12_issue_wrap(NLCheckedFragment *b, const NLCheckedFragment *c, NLCheckedNodeId i, const NLSemanticContext *w);
NLCheckStatus t12_issue_wrap(NLCheckedFragment *b, const NLCheckedFragment *c, NLCheckedNodeId i, const NLSemanticContext *w)
{
    const size_t keep = t12_limit; size_t owners = 0;
    if (b && b->function_target) object_size_read(b->function_target, offsetof(TargetLayout, owners), &owners);
    if (t12_only_issue) t12_limit = owners;
    t12_in_issue = true;
    NLCheckStatus s = t12_real(b, c, i, w);
    t12_in_issue = false; t12_limit = keep;
    if (s != NL_CHECK_OK || (b && b->quantity_return_receipt)) {
        t12_issue = (int)s;
        fprintf(stderr, "  issue status=%d receipt=%d owners_before=%zu\n", s, b->quantity_return_receipt != NULL, owners);
    }
    return s;
}
int main(int argc, char **argv)
{
    if (argc != 4) return 2;
    setvbuf(stdout, NULL, _IONBF, 0);
    Program p = {0};
    if (!prepare(&p, argv[3])) return 3;
    const size_t n = strtoull(argv[2], NULL, 10);
    t12_verbose = getenv("T12_VERBOSE") != NULL;
    if (!strcmp(argv[1], "alloc")) t12_at = n, t12_counting = true;
    if (!strcmp(argv[1], "limit")) t12_limit = n;
    if (!strcmp(argv[1], "issue")) t12_only_issue = true;
    const NLCheckStatus s = check(&p);
    t12_counting = false; t12_limit = SIZE_MAX; t12_only_issue = false;
    printf("STATUS %d entry=%d allocs=%zu hit=%zu in_receipt=%zu refused=%zu\n", s, p.entry != NULL, t12_n, t12_hit, t12_issue_malloc, t12_refused);
    if (s == NL_CHECK_OK) {
        char *out = NULL; size_t len = 0;
        const bool e = emit(&p, &out, &len);
        printf("EMIT %d %zu\n", e, len); free(out);
    } else {
        const NLCheckStatus again = check(&p);
        printf("RETRY %d\n", again);
    }
    destroy(&p);
    puts("END");
    return 0;
}
