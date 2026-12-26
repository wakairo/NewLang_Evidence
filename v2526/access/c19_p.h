#ifndef C19_H
#define C19_H
#include <stdint.h>
/* 試し：curl の struct Curl_easy は typedef が無い。欄の型は urldata.h のまま。呼び先は代役 */
typedef struct Curl_easy { struct { uint32_t speeder_c; } progress; int init; } Curl_easy;
static inline void pgrs_speedinit(Curl_easy *d) { d->init++; }
#include <stdbool.h>
#include <stdint.h>
#include <stddef.h>
_Static_assert(_Generic((((Curl_easy *)0)->progress.speeder_c), uint32_t: 1, default: 0), "Curl_easy.progress.speeder_c is not u32");
static inline void easy_set_speeder_c(Curl_easy *s, uint32_t v) { s->progress.speeder_c = v; }
#endif
