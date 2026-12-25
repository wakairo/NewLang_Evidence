/* 境目の確認の書き方そのものの反例。gcc-14 -fsanitize=address,undefined cside.c -c でなく、値だけを見る。 */
#include <stdint.h>
#include <stdio.h>
#include <stdbool.h>
/* 「番地＋長さが回らない」を掛け算で書くと、掛け算が先に回る */
static bool wrong(uintptr_t p, size_t n, size_t size) { return p + n * size >= p; }
static bool right(uintptr_t p, size_t n, size_t size) { return n <= (UINTPTR_MAX - p) / size; }
/* 重なり。先頭どうしの一致だけを見ると、ずれた重なりを通す */
static bool same_start(uintptr_t a, size_t an, uintptr_t b, size_t bn) { (void)an; (void)bn; return a == b; }
static bool overlap(uintptr_t a, size_t an, uintptr_t b, size_t bn) { return an && bn && a < b + bn && b < a + an; }
int main(void) {
    printf("wrap: wrong accepts %d, right accepts %d\n", wrong(4096, (size_t)1 << 61, 8), right(4096, (size_t)1 << 61, 8));
    printf("shifted overlap: same_start sees %d, interval sees %d\n", same_start(4096, 16, 4104, 8), overlap(4096, 16, 4104, 8));
    printf("neighbours: interval sees %d; empty inside: %d\n", overlap(4096, 8, 4104, 8), overlap(4096, 16, 4100, 0));
}
