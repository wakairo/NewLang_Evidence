. /tmp/env.sh; v=$1; D=/tmp/w/ab$v; mkdir -p $D; cp /home/user/p2476/src/semantic_check.c $D/sc.c
python3 - $v $D/sc.c <<'P'
import sys
v,p=sys.argv[1:];s=open(p).read()
R={'A':("        if (paths->owner[i]) {","        if (0 && paths->owner[i]) {"),
'B':("returned.value && returned.value <= prefix &&\n               returned.value <= check->function_value_prefix &&","returned.value &&"),
'C':("    if (check->terminated && !check->returned.type) {","    if (0 && check->terminated && !check->returned.type) {"),
'D':("if (!(owner && picked) &&","if (!owner &&"),
'F':("        retain_entry_world(branch, branch->result_world);\n    return body;","        *branch->result_world = true;\n    return body;"),
'G':("bool differ = count == 1 || owner;","bool differ = count == 1;"),
'H':("(owner || different_objects(","(different_objects("),
'I':("(separate_owner_exits(check) ||\n         different_objects(","(different_objects("),
}[v]
assert s.count(R[0])==1,(v,s.count(R[0]));open(p,'w').write(s.replace(*R))
P
[ $? = 0 ] || exit
gcc-14 -O1 -w -std=c17 -D_GNU_SOURCE -I/home/user/p2476/src -I/home/user/p2476/include -c $D/sc.c -o $D/sc.o && gcc-14 $D/sc.o $(ls /tmp/g/*.o | grep -v semantic_check) -o $D/nl 2>&1 | head -3
echo "$v: $(python3 -B /home/user/p2476/tests/p2476/helper_choice.py $D/nl gcc-14 none 2>&1 | tail -1 | cut -c1-150)"
