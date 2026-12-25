/* 確保する長さを volatile から読んで go に渡し、zlib の本体と比べる。生成Cと1つの file にする（run.sh） */
#include <stdio.h>
struct inflate_state { int mode; unsigned whave, wnext; unsigned char *window; };
typedef struct { struct inflate_state *state; } z_stream;
int inflateGetDictionary(z_stream *strm, unsigned char *dictionary, unsigned *dictLength);
static unsigned long n, bad;
static void one(size_t size, uint32_t have, uint32_t next, size_t room)
{
    volatile size_t vs = size; volatile uint32_t vh = have, vn = next;
    unsigned char *w = calloc(size + 1, 1), *a = calloc(room + 1, 1), *b = calloc(room + 1, 1);
    for (size_t i = 0, x = 3; i < size; i++, x += 7) { x %= 251; w[i] = (unsigned char)x; }
    uint32_t la = 99, lb = 99;
    int want;
    if (have > size || next > have) want = -2;
    else if (have > room) want = -5;
    else { struct inflate_state st = {16191, have, next, w}; z_stream z = {&st}; want = inflateGetDictionary(&z, a, &la); }
    nl_write_span_type_6 d = {b, room}; nl_write_span_type_10 l = {&lb, 1};
    int got = nl_fn_13(vs, vh, vn, d, l);
    n++; bad += got != want || la != lb || memcmp(a, b, room + 1) != 0;
    free(w); free(a); free(b);
}
int main(void)
{
    for (size_t s = 0; s <= 20; s++) for (uint32_t h = 0; h <= s + 1; h++) for (uint32_t x = 0; x <= h + 1; x++) for (int r = -1; r < 2; r++) if (r >= 0 || h) one(s, h, x, h + (size_t)(r + 1) - 1);
    size_t big[] = {255, 256, 4097, 32768, 100000};
    for (int i = 0; i < 5; i++) { uint32_t s = (uint32_t)big[i]; one(s, s, 0, s); one(s, s, s / 3, s); one(s, s, s, s + 5); one(s, s + 1, 1, s + 5); one(s, s, 1, s - 1); }
    printf("z32 runtime same %lu of %lu\n", n - bad, n);
    return bad != 0;
}
