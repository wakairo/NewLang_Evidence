/* 上流の本文をそのまま取り込む。利用者の型は先頭2要素が next, prev である。 */
#include "../upstream/insque.c"
#include <stddef.h>
typedef struct item { struct item *next, *prev; unsigned char payload; } Item;
#define NODE Item
#define INSERT insque
#define REMOVE remque
#include "t2_life.h"
