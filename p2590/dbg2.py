p='/tmp/m/up/src/integer_guard.c'; s=open(p).read()
s="#include <stdio.h>\n"+s
i=s.index("static bool ask_body(")
t=s[i:]
t=t.replace("        if (result && !kept)\n","""        if(getenv("QQ")){const NLLinearForm*Q=&questions[q%count];fprintf(stderr,"  kept%d found%d finds%d edge%d res%d q%zu/%zu:",kept,*found,finds,edge,result,q,count); for(size_t z=0;z<Q->count;++z) fprintf(stderr," %lld*a%zu(v%u)",(long long)Q->terms[z].factor,Q->terms[z].atom,(unsigned)l->atoms[Q->terms[z].atom].value); fprintf(stderr," + %lld  refusals %zu\\n",(long long)Q->constant,loop->refused?loop->refused->wrong:99);}
        if (result && !kept)
""",1)
s=s[:i]+t
s=s.replace("    refused->wrong += !all;","    if(getenv(\"QQ\")) fprintf(stderr,\"CLOSE all%d asked%zu\\n\",all,asked);\n    refused->wrong += !all;")
open(p,'w').write(s)
