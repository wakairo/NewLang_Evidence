#ifndef LIST2_H
#define LIST2_H
#include "list.h"
/* 拡張試料だけで使う。ノードを確保し直さずに、別のリストへ移す。 */
/* Moves node, which must be in from, to the end of to. Its address does not change. */
void list_move(List *from, List *to, Node *node);
#endif
