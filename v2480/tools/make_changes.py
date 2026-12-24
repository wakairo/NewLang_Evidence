"""変更3種をC版へ別々に加える。python3 -I make_changes.py C_DIR OUT_DIR"""
import pathlib, shutil, sys
C, O = map(pathlib.Path, sys.argv[1:])
def make(n, **files):
    d = O / n; shutil.rmtree(d, ignore_errors=True); shutil.copytree(C, d)
    for f in ('list2.h', 'list2.c', 'app2.c', 'trace.c'): (d / f).unlink()
    for f, ps in files.items():
        p = d / f.replace('_', '.'); t = p.read_text()
        for a, b in ps: assert t.count(a) == 1, (n, a); t = t.replace(a, b)
        p.write_text(t)
P = "        } else if (op == 'p') {\n"
make('change1', app_c=[('static void serve(void)\n', '''/* Removes the first node with the largest key. Returns that key, or -1 if the list is empty. */
static int remove_largest(List *list)
{
    Node *largest = list->head;
    for (Node *node = list->head; node; node = node->next)
        if (node->key > largest->key)
            largest = node;
    if (!largest)
        return -1;
    int key = largest->key;
    list_remove(list, largest);
    return key;
}

static void serve(void)
'''), (P, "        } else if (op == 'g') {\n            printf(\"g %d\\n\", remove_largest(&list));\n" + P)])
make('change2', list_h=[('#endif\n', '/* Returns how many nodes have this key. */\nsize_t list_count(const List *list, unsigned char key);\n#endif\n')],
     list_c=[('void list_remove(', 'size_t list_count(const List *list, unsigned char key)\n{\n    size_t count = 0;\n    for (const Node *node = list->head; node; node = node->next)\n        count += node->key == key;\n    return count;\n}\n\nvoid list_remove(')],
     app_c=[("op == 'r') &&", "op == 'r' || op == 'n') &&"), (P, "        } else if (op == 'n') {\n            printf(\"n %zu\\n\", list_count(&list, key));\n" + P)])
make('change3', list_h=[('#endif\n', '/* Adds a new node right after node, which must be in list. On allocation failure returns\n * false and leaves the list unchanged. O(1). */\nbool list_insert_after(List *list, Node *node, unsigned char key);\n#endif\n')],
     list_c=[('Node *list_find(', '''bool list_insert_after(List *list, Node *node, unsigned char key)
{
    Node *added = malloc(sizeof *added);
    if (!added)
        return false;
    *added = (Node){.next = node->next, .prev = node, .key = key};
    if (node->next)
        node->next->prev = added;
    else
        list->tail = added;
    node->next = added;
    return true;
}

Node *list_find(''')],
     app_c=[(P, "        } else if (op == 'i') {\n            unsigned char added;\n            if (scanf(\"%hhu,%hhu\", &key, &added) != 2)\n                break;\n            Node *node = list_find(&list, key);\n            printf(\"i %d\\n\", node && list_insert_after(&list, node, added));\n" + P)])
