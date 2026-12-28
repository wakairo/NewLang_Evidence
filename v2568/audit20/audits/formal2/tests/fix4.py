exec(open('tmp/fix2.py').read().split("ed('A'")[0])
ed('B',[("        return it;\n    }\n    //@ assert *head","        //@ assert \\exists integer j; 0 <= j < s->count && it == s->items + j;\n        return it;\n    }\n    //@ assert *head"),
("    return &s->items[s->count - 1];","    //@ assert \\let j = s->count - 1; 0 <= j < s->count && &s->items[s->count - 1] == s->items + j;\n    return &s->items[s->count - 1];")])
