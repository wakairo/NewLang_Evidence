import re
from pathlib import Path


def replace_once(source, old, new):
    assert source.count(old) == 1, old
    return source.replace(old, new, 1)


def array_observer(source):
    projection = re.search(r"const nl_option_11 nl_array4_copy = nl_array4_loan\[(\d+)\];", source)
    assert projection
    index = projection[1]
    source = replace_once(source, projection[0], f"""size_t trial_index = 4;
        size_t trial_offset = sizeof(nl_local_1);
        const nl_option_11 *const trial_element = &nl_array4_loan[{index}];
        for (size_t slot = 0; slot < 4; ++slot) {{
            if (trial_element == &nl_local_1[slot]) trial_index = slot;
        }}
        for (size_t offset = 0; offset < sizeof(nl_local_1); ++offset) {{
            if ((const void *)trial_element ==
                (const void *)((const unsigned char *)&nl_local_1 + offset))
                trial_offset = offset;
        }}
        const nl_option_11 nl_array4_copy = *trial_element;
        printf("access %zu %zu %zu %zu\\n", trial_index, trial_offset,
               sizeof(*trial_element), sizeof(nl_local_1));""")
    source = replace_once(source, "    nl_type_10 nl_local_2 =", "    unsigned trial_writes = 0;\n    nl_type_10 nl_local_2 =")
    source = replace_once(source, "nl_array4_match = (uint8_t)1;", 'nl_array4_match = (uint8_t)1;\n            puts("arm none");')
    source = replace_once(source, "*nl_array4_writer = nl_array4_incoming;", """*nl_array4_writer = nl_array4_incoming;
                ++trial_writes;
                printf("arm some %u %u %u\\n", (unsigned)nl_array4_incoming,
                       (unsigned)nl_array4_old,
                       (unsigned)(nl_array4_writer == &nl_local_2.f0));""")
    source = replace_once(source, "(void)nl_array4_match;", 'printf("selected %u\\n", (unsigned)nl_array4_match);\n        (void)nl_array4_match;')
    drive = re.search(r"const uint8_t (nl_local_\d+) = nl_local_2.f0;", source)
    ceiling = re.search(r"const uint8_t (nl_local_\d+) = nl_local_2.f1;", source)
    assert drive and ceiling
    source = replace_once(source, f"(void){ceiling[1]};", f"""(void){ceiling[1]};
    printf("settings %u %u %u\\n", (unsigned){drive[1]}, (unsigned){ceiling[1]},
           trial_writes);
    printf("board %u\\n", (unsigned)(nl_local_1[0].tag == NL_ARRAY4_NONE &&
           nl_local_1[1].tag == NL_ARRAY4_NONE &&
           nl_local_1[2].tag == NL_ARRAY4_NONE + 1 && nl_local_1[2].payload == 74 &&
           nl_local_1[3].tag == NL_ARRAY4_NONE));""")
    return "#include <stdio.h>\n" + source


def serial_observer(source):
    source = replace_once(source, "*nl_local_8 = nl_incoming_4;", """*nl_local_8 = nl_incoming_4;
            printf("change %zu %zu %u\\n", nl_replace_old_4, *nl_local_8,
                   (unsigned)(nl_local_8 == &nl_local_4.f0));""")
    source = replace_once(source, "nl_if_value_1_3 = 1;", 'nl_if_value_1_3 = 1;\n        puts("busy arm");')
    source = replace_once(source, "    (void)nl_local_15;\n    return;", """    (void)nl_local_15;
    printf("staged %u %zu %u %zu\\n", (unsigned)nl_local_9.f1, nl_local_9.f0.f0,
           (unsigned)nl_local_9.f0.f1, nl_local_9.f2);
    printf("busy %u %zu %u %zu\\n", (unsigned)nl_local_15.f1, nl_local_15.f0.f0,
           (unsigned)nl_local_15.f0.f1, nl_local_15.f2);
    printf("caller %zu %u\\n", nl_local_21, (unsigned)nl_local_22);
    return;""")
    return "#include <stdio.h>\n" + source


for name, instrument in (("fixed_applied", array_observer),
                         ("fixed_absent", array_observer),
                         ("serial", serial_observer)):
    source = Path(f"raw/{name}.generated.c").read_text()
    Path(f"raw/{name}.observed.c").write_text(instrument(source))
