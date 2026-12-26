/* 同じ要素型の2つの範囲が、要素の途中で重なる時 */
#include <stdint.h>
#include <stdio.h>
#include <string.h>
struct tok { uint32_t kind; int32_t start, end, size; };
/* aの start を書いても、bの start 以外の欄は変わらない、という欄ごとの事実を使う本体 */
static int32_t body(struct tok *a, size_t an, struct tok *b, size_t bn) { (void)an; (void)bn; uint32_t k = b[0].kind; a[0].start = 77; return b[0].kind == k; }
static int ok(const void *a, size_t an, const void *b, size_t bn, size_t size) { uintptr_t x=(uintptr_t)a, y=(uintptr_t)b; if (!an||!bn||x>=y+bn*size||y>=x+an*size) return 1; return (x>y?x-y:y-x)%size==0; }
int main(void) { int32_t m[12]={0}; struct tok *a=(void*)m, *b=(void*)(m+1), *c=(void*)(m+4);
 printf("ずれ4バイト：事実が保たれた=%d 確認=%d／1要素ずれ：確認=%d／同じ：確認=%d\n", body(a,2,b,2), ok(a,2,b,2,16), ok(a,2,c,1,16), ok(a,2,a,2,16)); }
