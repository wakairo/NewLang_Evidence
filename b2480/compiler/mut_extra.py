M+=[
("release ends nothing","                end_members(c, domain, fact);","                (void)0;"),
("new node also told apart from itself-less","    if (!a || !b || a == b || facts_apart(c, a, b) || !c->members[a - 1].live ||","    if (!a || !b || facts_apart(c, a, b) || !c->members[a - 1].live ||"),
("unequal on both edges","        if (i == 1 && !logical &&","        if (!logical &&"),
("loop head keeps a common fact","    if (common && common <= c->member_count && !check->iterating_join &&","    if (common && common <= c->member_count &&"),
("change does not blur aliases","    return !domain || blur_members(","    return true || blur_members("),
("stored link not weighed","        (domain > check->symbolic_domains &&\n         !package_closed(c, incoming->results[0].value, domain, 0))) {","        0) {"),
("added link not weighed","                (domain > check->symbolic_domains &&\n                 !package_closed(c, first, domain, 0))) {","                0) {"),
("parent keeps pairs an edge lost","        c->apart[i].ending |= i >= edge->apart_count || !edge->apart[i].live;","        ;"),
("ref place not dropped with its fact","            !c->members[c->places[i].member_fact - 1].live)\n            nl_raw_forget_root(c, i + 1);\n}\n\n/* The parent","            0)\n            nl_raw_forget_root(c, i + 1);\n}\n\n/* The parent"),
("vacuous edge believed","        if (value.member && world->members[value.member - 1].vacuous)\n            continue;","        if (value.member && !nl_link_domain(world, value))\n            continue;"),
]
