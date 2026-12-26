#include <stdlib.h>
#include <stdio.h>
int main(){ void*p=malloc(8); void*q=realloc(p,0); printf("realloc0 %s, malloc0 %s\n", q?"nonnull":"NULL", malloc(0)?"nonnull":"NULL"); }
