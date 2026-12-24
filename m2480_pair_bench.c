#include <stdio.h>
#include <stdlib.h>
#include <time.h>
typedef struct N{struct N*n,*p;unsigned k;}N;
#define NI __attribute__((noinline))
NI void mv_c(N*r,N*e){e->p->n=e->n;e->n->p=e->p;N*l=r->p;e->n=r;e->p=l;l->n=e;r->p=e;}
static inline void join(N*a,N*b){if(a){N*o=a->n;if(o)o->p=0;a->n=b;}if(b){N*o=b->p;if(o)o->n=0;b->p=a;}}
NI void mv_j(N*r,N*e){join(e->p,e->n);N*l=r->p;N*n=l->n;join(e,n);join(l,e);}
static inline void det(N*e){N*n=e->n,*p=e->p;e->n=0;e->p=0;if(p)p->n=n;if(n)n->p=p;}
static inline int att(N*p,N*e){if(e->n||e->p)return 0;N*n=p->n;e->n=n;e->p=p;p->n=e;if(n)n->p=e;return 1;}
NI void mv_a(N*r,N*e){det(e);if(!att(r->p,e))abort();}
static double now(){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec*1e9+t.tv_nsec;}
static int cmp(const void*a,const void*b){double x=*(double*)a,y=*(double*)b;return (x>y)-(x<y);}
int main(int c,char**v){int n=atoi(v[1]);int M=n<10000?2000000:n;N**x=malloc(sizeof*x*n);unsigned*q=malloc(4*M);
 for(int i=0;i<n;i++)x[i]=malloc(sizeof(N));srand(1);N r={&r,&r,0};
 for(int i=0;i<n;i++){N*e=x[i];e->n=&r;e->p=r.p;r.p->n=e;r.p=e;}
 for(int i=0;i<M;i++)q[i]=((unsigned)rand()*32768u+rand())%n;
 void(*f[3])(N*,N*)={mv_c,mv_j,mv_a};static double t[3][31];
 for(int w=0;w<M;w++)mv_c(&r,x[q[w]]);
 for(int k=0;k<15;k++)for(int g=0;g<3;g++){double s=now();for(int i=0;i<M;i++)f[g](&r,x[q[i]]);t[g][k]=(now()-s)/M;}
 int cnt=0;for(N*e=r.n;e!=&r;e=e->n){if(e->n->p!=e)abort();cnt++;}if(cnt!=n)abort();
 for(int g=0;g<3;g++)qsort(t[g],15,8,cmp);
 printf("n=%d ns/op C直接 %.1f [%.1f-%.1f]  join %.1f (%.2f)  attach/detach %.1f [%.1f-%.1f] (%.2f)\n",n,t[0][7],t[0][3],t[0][11],t[1][7],t[1][7]/t[0][7],t[2][7],t[2][3],t[2][11],t[2][7]/t[0][7]);}
