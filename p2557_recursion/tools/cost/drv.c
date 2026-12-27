#include <pthread.h>
#include <stdlib.h>
#include <stdio.h>
int pank_main(void); static void*r(void*p){(void)p;pank_main();return 0;}
int main(int c,char**v){(void)c;pthread_attr_t a;pthread_attr_init(&a);if(pthread_attr_setstacksize(&a,strtoul(v[1],0,0)))return 9;pthread_t t;if(pthread_create(&t,&a,r,0))return 8;pthread_join(t,0);return 0;}
