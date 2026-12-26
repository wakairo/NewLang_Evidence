#include "a.h"
#include <stdio.h>
#include <stdlib.h>
#define D(p) NLLinearAnswer p##_proves(const NLLinearFact*,const NLLinearForm*,NLLinearMaximum,const void*,NLLinearMemory*);NLLinearAnswer p##_agreed(const NLLinearFact*,const NLLinearForm*,NLLinearMaximum,const void*,NLLinearMemory*);NLLinearAnswer p##_contradicts(const NLLinearFact*,NLLinearMaximum,const void*,NLLinearMemory*);
D(b) D(c) D(d) D(e)
static NLWide MX; static NLWide mx(const void*x,size_t a){(void)x;return a==2?3:MX;}
static unsigned long s; static int R(int n){s=s*6364136223846793005UL+1442695040888963407UL;return (int)((s>>33)%n);}
int main(int c,char**v){setvbuf(stdout,0,_IOLBF,0);long A=atol(v[1]),B=atol(v[2]);long n[4][3][3]={{{0}}},bad=0,big=0;NLLinearMemory m={0};
 for(long i=A;i<B;i++){s=i*7919+3;MX=R(3)?1000:(((NLWide)1<<64)-1);int na=2+R(5),nf=2+R(9);NLLinearFact f[12]={0};
  for(int k=0;k<nf;k++){int cnt=0;for(int x=0;x<na&&cnt<3;x++)if(R(2)){int q=R(7)-3;if(!q)continue;f[k].form.terms[cnt].atom=x;f[k].form.terms[cnt++].factor=q;}f[k].form.count=cnt;f[k].form.constant=R(9)-4;if(!cnt)f[k].form.constant=-1;f[k].unequal=cnt&&!R(6);f[k].next=k?&f[k-1]:0;}
  NLLinearForm g={0};g.count=1;g.terms[0].atom=R(na);g.terms[0].factor=R(2)?1:-1;g.constant=R(5)-3;const NLLinearFact*F=&f[nf-1];
  #define Q(p,M) {p##_proves(F,&g,mx,0,M),p##_agreed(F,&g,mx,0,M),p##_contradicts(F,mx,0,M)}
  NLLinearAnswer x[4][3]={Q(a,&m),Q(b,0),Q(c,0),Q(d,0)};
  for(int p=0;p<4;p++)for(int q=0;q<3;q++){n[p][q][x[p][q]]++;
    if(p!=1&&x[p][q]!=NL_LINEAR_LIMIT&&x[1][q]!=NL_LINEAR_LIMIT&&x[p][q]!=x[1][q]){bad++;if(bad<8)printf("!!! seed %ld ver %c q%d %d vs %d\n",i,"abcd"[p],q,x[p][q],x[1][q]);}}
  if(x[0][2]==NL_LINEAR_NO||x[0][0]==NL_LINEAR_NO){if(nf>5&&i%50==0){big++;NLLinearAnswer y=e_contradicts(F,mx,0,0),z=e_proves(F,&g,mx,0,0);
     if((x[0][2]==0&&y==1)||(x[0][0]==0&&z==1)){printf("!!! wide seed %ld\n",i);bad++;}}}
 }for(int p=0;p<4;p++){printf("%c",'a'+p);for(int q=0;q<3;q++)printf("  no %ld yes %ld lim %ld;",n[p][q][0],n[p][q][1],n[p][q][2]);puts("");}printf("bad %ld wide %ld\n",bad,big);}
