/* HAND-WRITTEN C (not compiler output): following an old link after its address was reused. */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
struct node { uintptr_t next; unsigned char payload; };
int main(void){ struct node *a=malloc(sizeof *a),*b=malloc(sizeof *b); if(!a||!b) return 2;
 b->payload=2; a->next=(uintptr_t)b; free(b);
 struct node *c=malloc(sizeof *c); if(!c) return 2; c->payload=3;
 printf("same address=%d ", a->next==(uintptr_t)c); fflush(stdout);
 printf("old link reads %d\n", ((struct node*)(void*)a->next)->payload); free(c); free(a); return 0; }
