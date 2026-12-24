n=$1; W=/home/user/w; cd /home/user/NewLang_Compiler; rm -rf $W/v-$n $W/l/$n; mkdir -p $W/l; git worktree list >/dev/null; mkdir $W/v-$n; git archive HEAD | tar x -C $W/v-$n
python3 - $W/v-$n $n <<'P'
import sys
d,n=sys.argv[1:]
M={
'q-ignore':('src/parser.c','        field->view.data.receiver.name = name->view.data.receiver.name;\n','        (void)name;\n'),
'q-swap':('src/parser.c','        field->view.data.receiver.name = name->view.data.receiver.name;\n','        field->view.data.receiver.name = field->view.data.receiver.field;\n        field->view.data.receiver.field = name->view.data.receiver.name;\n'),
'q-dup':('src/semantic_check.c','            if (strcmp(names[i], names[j]) == 0) {\n                fail(check, NL_CHECK_SEMANTIC_ERROR, spans[i],\n                     "P5-DUPLICATE-RECEIVER"','            if (!destructure && strcmp(names[i], names[j]) == 0) {\n                fail(check, NL_CHECK_SEMANTIC_ERROR, spans[i],\n                     "P5-DUPLICATE-RECEIVER"'),
'q-fresh':('src/semantic_check.c','if (names[i] == NULL || !fresh_name(check, names[i], spans[i]))','if (names[i] == NULL || (!destructure && !fresh_name(check, names[i], spans[i])))'),
'q-wild':('src/parser.c','            source_name(parser, NL_SYNTAX_RECEIVER, true);\n        if (name == NULL)\n            return NULL;\n        field','            source_name(parser, NL_SYNTAX_RECEIVER, false);\n        if (name == NULL)\n            return NULL;\n        field'),
'q-gen':('src/semantic_check.c','nl_syntax_node_view(field)->data.receiver.name))\n            return true;','nl_syntax_node_view(field)->data.receiver.field))\n            return true;'),
}
f,a,b=M[n]; p=d+'/'+f; s=open(p).read(); assert s.count(a)==1,(n,s.count(a)); open(p,'w').write(s.replace(a,b))
P
cmake -G Ninja -S $W/v-$n -B $W/l/$n -DNEWLANG_FRONTEND_ONLY=ON -DBUILD_TESTING=OFF -DCMAKE_BUILD_TYPE=Debug -DCMAKE_C_COMPILER=gcc-14 >/dev/null; ninja -C $W/l/$n newlangc 2>&1 | grep -E "error|FAILED" -A5
python3 -B tests/p2489/run.py $W/l/$n/newlangc gcc-14 none >/tmp/$n.log 2>&1 && echo "$n SURVIVED" || { echo "$n caught: $(grep -oE '/[a-z-]+\.nl|\[P[0-9A-Z-]+\]' /tmp/$n.log | tail -2 | tr '\n' ' ')"; }
