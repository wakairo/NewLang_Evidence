import subprocess,os
E=[('q-two','|| (k && e->values[0].value != passed))',')'),
('q-dep','           c->values[id - 1].carrier == NL_CARRIER_LOOSE &&\n           c->values[id - 1].dependencies == NL_DEPENDENCY_FREE;','           c->values[id - 1].carrier == NL_CARRIER_LOOSE;'),
('q-pre','edge->count == 1 && id && id <= check->function_value_prefix &&','edge->count == 1 && id && check->function_value_prefix &&'),
('q-ref','            return false;\n        refresh_sum_bindings(check, payload);\n        return true;','            return false;\n        return true;'),
('q-part','        return join_copy_sum(check, place, incoming, count, parted, span);\n    const NLPlaceId parent','        return join_copy_sum(check, place, incoming, count, (EdgesParted){SIZE_MAX, SIZE_MAX}, span);\n    const NLPlaceId parent'),
('q-field','            if (!join_copy_place(check, field, fields, count, parted, span))\n                return false;','            if (i && !join_copy_place(check, field, fields, count, parted, span))\n                return false;')]
for n,a,b in E:
    os.makedirs('/tmp/c/'+n,exist_ok=True); subprocess.run(f'git -C /tmp/c/n1 archive HEAD | tar x -C /tmp/c/{n}',shell=True)
    p=f'/tmp/c/{n}/src/semantic_check.c'; s=open(p).read(); print(n,s.count(a)); open(p,'w').write(s.replace(a,b))
