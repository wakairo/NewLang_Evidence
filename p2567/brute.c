/* Random small questions; every answer against all values. */
#include "lf.c"
#include <stdio.h>
#include <string.h>
static uint64_t st;
static size_t below(size_t n){st^=st<<13;st^=st>>7;st^=st<<17;return (size_t)(st>>20)%n;}
static NLWide mx(const void*a,size_t i){return ((const NLWide*)a)[i];}
int main(int c,char**v){(void)c;st=strtoull(v[1],0,10)*0x9E3779B97F4A7C15ull+7;size_t N=strtoull(v[2],0,10);
 size_t C[3][3][2]={0},bad=0,badno=0;
 for(size_t r=0;r<N;++r){ enum{F=24}; NLLinearFact f[F]; memset(f,0,sizeof f); NLWide m[7]; size_t atoms=3+below(4), n=2+below(F-2); 
  for(size_t i=0;i<7;++i)m[i]=1+(NLWide)below(atoms>5?3:4);
  NLLinearForm g={0};
  for(size_t i=0;i<=n;++i){NLLinearForm*o=i<n?&f[i].form:&g; memset(o,0,sizeof *o); o->constant=(NLWide)below(7)-3; size_t k=1+below(4);
   for(size_t j=0;j<k;++j){NLWide a=(NLWide)below(7)-3;if(!a)continue;NLLinearForm one={.count=1,.terms={{below(atoms),a}}};nl_linear_add(o,&one,1);}
   if(i<n){f[i].unequal=!below(6);f[i].next=i+1<n?&f[i+1]:NULL;}}
  bool sat=false,cex=false; NLWide x[7]={0}; 
  for(;;){bool ok=true;for(size_t i=0;ok&&i<n;++i){NLWide s=f[i].form.constant;for(size_t t=0;t<f[i].form.count;++t)s+=f[i].form.terms[t].factor*x[f[i].form.terms[t].atom];ok=f[i].unequal?s!=0:s<=0;}
   if(ok){sat=true;NLWide s=g.constant;for(size_t t=0;t<g.count;++t)s+=g.terms[t].factor*x[g.terms[t].atom];if(s>0)cex=true;if(cex)break;}
   size_t i=0;while(i<atoms&&x[i]==m[i])x[i++]=0;if(i==atoms)break;++x[i];}
  NLLinearAnswer p=nl_linear_proves(f,&g,mx,m,NULL),q=nl_linear_contradicts(f,mx,m,NULL),a=nl_linear_agreed(f,&g,mx,m,NULL);
  ++C[0][p][cex];++C[1][q][sat];++C[2][a][cex];
  if((p==NL_LINEAR_YES&&cex)||(q==NL_LINEAR_YES&&sat)||(a==NL_LINEAR_YES&&cex)){++bad;}
 }
 const char*k[3]={"proves","contradicts","agreed"};
 for(int i=0;i<3;++i)printf("%s: NO %zu/%zu YES %zu/%zu LIMIT %zu/%zu (true/false in the model)\n",k[i],C[i][NL_LINEAR_NO][0],C[i][NL_LINEAR_NO][1],C[i][NL_LINEAR_YES][0],C[i][NL_LINEAR_YES][1],C[i][NL_LINEAR_LIMIT][0],C[i][NL_LINEAR_LIMIT][1]);
 printf("wrong YES %zu\n",bad);(void)badno;return bad!=0;}
