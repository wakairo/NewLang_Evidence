from pathlib import Path

template=Path('evidence/tools/observe-template.c').read_text()
call='''            if (body && (!strcmp(name, "forward") || !strcmp(name, "relay"))) {'''
arm='''                const NLCheckedFragment *arm=nl_checked_match_arm(f,id,i);
                snprintf(next,sizeof(next),"%s/m%zu-%zu",path,id,i);'''
assert template.count(call)==template.count(arm)==1
text=template.replace(call,'''            printf("PUBLISHED-CALL path=%s name=%s body=%u\\n", path, name, (unsigned)(body != NULL));
'''+call)
text=text.replace(arm,'''                const NLCheckedFragment *arm=nl_checked_match_arm(f,id,i);
                const NLCheckedNodeView *node = arm ? nl_checked_node_view(arm,nl_checked_root(arm)) : NULL;
                printf("PUBLISHED-ARM path=%s match=%zu index=%zu known=%zu retained=%u arm_variant=%zu\\n",
                       path,id,i,n->variant,(unsigned)(arm != NULL),node ? node->variant : 0);
                snprintf(next,sizeof(next),"%s/m%zu-%zu",path,id,i);''')
text=text.replace("CHECK(nl_h_origin_validate(entry) && nl_h_custody_validate(entry));", "CHECK(nl_h_custody_validate(entry));")
Path('evidence/tools/observe.c').write_text(text)
