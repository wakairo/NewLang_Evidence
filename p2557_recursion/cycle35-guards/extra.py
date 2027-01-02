Z='((void)fputs("GUARD-REACHED\\n", stderr), '
X={
'T4':('trap L4','"the owner that this iteration received still has to be "',Z+'"the owner that this iteration received still has to be ")'),
'T8':('trap L8','        if (original[i].allocation == members[1])\n            return false;','        if (original[i].allocation == members[1])\n            return (void)fputs("GUARD-REACHED\\n", stderr), false;'),
'T11':('trap L11','!same_current_place(before->places[j], post[i]->places[j]))\n                return false;','!same_current_place(before->places[j], post[i]->places[j]))\n                return (void)fputs("GUARD-REACHED\\n", stderr), false;'),
'T13':('trap L13','         c->places[root - 1].governing_domain != domain))\n        return true;','         c->places[root - 1].governing_domain != domain && fputs("GUARD-REACHED\\n", stderr) > 0))\n        return true;'),
'N11':('L11 no content check','                !same_current_place(before->places[j], post[i]->places[j]))\n                return false;','                false)\n                return false;'),
'T2':('trap tags at continue','if (edges[i].tags & ~loop->replaced_tags[i] ||','if ((edges[i].tags & ~loop->replaced_tags[i] && fputs("GUARD-REACHED\\n", stderr) > 0) ||'),
}
X['T4']=('trap L4',' "P5-SCOPE-OBLIGATION",\n                 "the owner that this iteration',' (fputs("GUARD-REACHED\\n", stderr), "P5-SCOPE-OBLIGATION"),\n                 "the owner that this iteration')
X|={
'U11':('I11 and say what the retry sees','if (edges[i].tags & ~loop->replaced_tags[i] ||\n            readonly & ~loop->readonly_owners) {','if (edges[i].tags & ~loop->replaced_tags[i])\n            fprintf(stderr, "PASSED-UNKNOWN-TAG\\n");\n        if (readonly & ~loop->readonly_owners) {'),
'V11':('say when a parameter is entered','    const uint64_t tags = loop->replaced_tags[slot] |= edge.tags;','    const uint64_t tags = loop->replaced_tags[slot] |= edge.tags;\n    fprintf(stderr, "ENTER slot %zu tags %llx edge %llx payload %u\\n", slot, (unsigned long long)tags, (unsigned long long)edge.tags, (unsigned)edge.payload);'),
}
