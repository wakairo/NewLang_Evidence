p='/tmp/m/up/src/integer_guard.c'; s=open(p).read()
i=s.index("static bool keep_relation(")
s=s[:i]+s[i:].replace("    *kept = false;\n","""    *kept = false;
    if(getenv("QQ")){fprintf(stderr,"KEEP body%u count%zu wrong%zu trials%zu listed%d tried%d drift%d refu%zu:",(unsigned)body->scalar_loop_site,loop->count,loop->wrong,loop->trial_count,lists_relation(loop,relation),tried(loop,relation,false),drifts(loop,relation),loop->refused?loop->refused->wrong:99);
    for(size_t z=0;z<relation->count;++z) { fprintf(stderr," %lld*v%u",(long long)relation->terms[z].factor,(unsigned)relation->terms[z].atom.value); }
 fprintf(stderr," + %lld\\n",(long long)relation->constant);}
""",1)
s=s.replace("        give_up(loop, relation);\n        return true;","        if(getenv(\"QQ\")) { fprintf(stderr,\"  GIVEUP entry\\n\"); }\n        give_up(loop, relation);\n        return true;")
open(p,'w').write(s)
