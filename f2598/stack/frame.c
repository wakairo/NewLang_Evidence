/* 一番低い所だけに書く、大きなフレーム。N はバイト数。DEPTH 段くり返す */
#include "big.h"
#ifndef DEPTH
#define DEPTH 1
#endif
__attribute__((noinline)) static uint64_t down(uint64_t x, size_t i, int d) {
    volatile unsigned char a[N];
    a[0] = (unsigned char)x;
    __asm__ volatile("" : : "r"(a) : "memory"); /* 配列を小さくさせない */
    const uint64_t r = d ? down(x + 1, i, d - 1) : 0;
    return r + a[0];
}
uint64_t big(uint64_t x, size_t i) { return down(x, i, DEPTH - 1); }
