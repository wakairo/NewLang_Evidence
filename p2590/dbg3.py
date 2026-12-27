p='/tmp/m/up/src/integer_guard.c'; s=open(p).read()
s="#include <stdio.h>\n"+s
a="        *found = linear_inquiry(&l, goal, path, &contradictory);"
s=s.replace(a,a+"""
        if(getenv("QI")&&!goal->relation){fprintf(stderr,"INQ found%d contra%d limit%d finds%d copies%d goal",*found,contradictory,l.undecided,path.finds,copies_only);for(size_t z=0;z<l.goal.count;++z) fprintf(stderr," %lld*a%zu(v%u)",(long long)l.goal.terms[z].factor,l.goal.terms[z].atom,(unsigned)l.atoms[l.goal.terms[z].atom].value); fprintf(stderr," + %lld\\n",(long long)l.goal.constant);
        if(!*found) for(const NLLinearFact*F=l.known;F;F=F->next){fprintf(stderr,"   K%s",F->unequal?"!=":"");for(size_t z=0;z<F->form.count;++z) fprintf(stderr," %lld*a%zu(v%u)",(long long)F->form.terms[z].factor,F->form.terms[z].atom,(unsigned)l.atoms[F->form.terms[z].atom].value); fprintf(stderr," + %lld\\n",(long long)F->form.constant);}}""")
open(p,'w').write(s)
