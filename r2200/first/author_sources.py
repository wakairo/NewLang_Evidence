from pathlib import Path
from textwrap import dedent, indent

here = Path(__file__).resolve().parent
source_dir = here / "source"
decl = "struct Cell { link: Option<ptr<Cell>>, datum: u8, }"

def block(text):
    return dedent(text).strip()

def raw(bundle):
    return f"let OneBacking {{ allocation, raw }} = {bundle};\ndeallocate(allocation, raw);"

def initialize(placement, domain, location, datum):
    return block(f"""
        let {placement} = into_slot<Cell>(raw);
        let {domain} = lifetime_domain();
        let {location} = loan_read({domain}) {{ |stable|
            initialize({placement},
                Cell {{ link: Option<ptr<Cell>>::None, datum: u8({datum}) }},
                stable)
        }};
    """)

def cleanup(domain, location, owner):
    return block(f"""
        let empty = loan_exclusive_read({domain}) {{ |ending|
            destroy({location}, ending)
        }};
        let full = erase_slot<Cell>(empty);
        finalize_domain({domain});
        deallocate({owner}, full);
    """)

def typed(bundle, datum, escape=False):
    observation = block("""
        let escaped = loan_read(life) { |stable|
            let access = ref_from_ptr(read, location, stable);
            access
        };
        let observed_link = read(escaped@link);
    """) if escape else block("""
        let observed_link = loan_read(life) { |stable|
            let access = ref_from_ptr(read, location, stable);
            read(access@link)
        };
    """)
    return "\n".join((
        f"let OneBacking {{ allocation, raw }} = {bundle};",
        initialize("vacant", "life", "location", datum),
        observation,
        cleanup("life", "location", "allocation"),
    ))

def main(some):
    return f"""fn main() -> unit {{
    match try_allocate_one<Cell>() {{
        None => {{ unit }},
        Some(first) => {{
            match try_allocate_one<Cell>() {{
                None => {{
{indent(raw("first"), " " * 20)}
                    unit
                }},
                Some(second) => {{
{indent(some, " " * 20)}
                    unit
                }},
            }}
        }},
    }}
}}"""

def choice(tail_true, tail_false, *, result="picked"):
    cond = "choose_first"
    op = f"let {result} = " if result else ""
    end = ";" if result else ""
    return f"""{op}if ({cond}) {{
{indent(tail_true, " " * 4)}
}} else {{
{indent(tail_false, " " * 4)}
}}{end}"""

def selected(first_exit=False, second_exit=False, *, no_first_release=False, no_second_release=False):
    first_arm = "" if no_second_release else raw("right") + "\n"
    second_arm = "" if no_first_release else raw("left") + "\n"
    first_arm += "return left;" if first_exit else "left"
    second_arm += "return right;" if second_exit else "right"
    if first_exit and second_exit:
        return choice(first_arm, second_arm, result=None)
    effect = ""
    if first_exit or second_exit:
        witness = 83 if first_exit else 147
        effect = f"\nlet continuation_observation = u8({witness});\nlet resumed = picked;\nresumed"
    return choice(first_arm, second_arm) + (effect or "\npicked")

def selector(body):
    return f"""fn select_original(choose_first: bool, left: OneBacking, right: OneBacking) -> OneBacking {{
{indent(body, " " * 4)}
}}"""

def fixtures(name, helper, *, shape=False):
    for arm, flag, tag in (("true", "true", 37), ("false", "false", 211)):
        matched = f"let choose_first = {flag};\n"
        matched += "let chosen = select_original(choose_first, first, second);\n"
        if shape:
            matched += "let independently_placed = chosen;\n"
        matched += typed("independently_placed" if shape else "chosen", tag)
        put(f"{name}-{arm}", selector(helper), main(matched))

def put(name, *parts):
    path = source_dir / f"{name}.nl"
    content = "\n\n".join((decl, *parts)) + "\n"
    path.write_text(content, encoding="utf-8", newline="\n")

for flag in ("true", "false"):
    arms = choice(raw("second") + "\nfirst", raw("first") + "\nsecond")
    put(f"n2-raw-{flag}", main(f"let choose_first = {flag};\n{arms}\n{raw('picked')}"))

fixtures("n2-typed", selected())
fixtures("r1-then", selected(first_exit=True))
fixtures("r1-else", selected(second_exit=True))
fixtures("r0", selected(first_exit=True, second_exit=True))
fixtures("shape", selected(), shape=True)

producer = block("""
    fn detach(link: ref<write, Option<ptr<Cell>>>, loc: ptr<Cell>,
              held: Allocation, domain: LifetimeDomain) -> LiveTail {
        let previous = replace(link, Option<ptr<Cell>>::None);
        return LiveTail { owned_ptr: loc, owned_allocation: held, owned_domain: domain };
    }
""")
terminal = "fn terminate(loc: ptr<Cell>, held: Allocation, domain: LifetimeDomain) -> unit {\n"
terminal += indent(block("""
    loan_read(domain) { |stable|
        let access = ref_from_ptr(read, loc, stable);
        unit
    };
""") + "\n" + cleanup("domain", "loc", "held") + "\nunit", " " * 4) + "\n}"

for flag in ("true", "false"):
    live_some = "\n".join((
        "let OneBacking { allocation, raw } = second;",
        "let tail_owner = allocation;",
        initialize("tail_vacant", "tail_life", "tail_loc", 167),
        block("""
            let previous = loan_read(head_life) { |stable|
                let write_head = ref_from_ptr(write, head_loc, stable);
                replace(write_head@link, Option<ptr<Cell>>::Some(tail_loc))
            };
            let committed = loan_read(head_life) { |stable|
                let read_head = ref_from_ptr(read, head_loc, stable);
                read(read_head@link)
            };
            match committed {
                None => { unit },
                Some(location) => {
                    loan_read(tail_life) { |stable|
                        let tail_access = ref_from_ptr(read, location, stable);
                        unit
                    }
                },
            };
            let packet = loan_read(head_life) { |stable|
                let write_head = ref_from_ptr(write, head_loc, stable);
                detach(write_head@link, tail_loc, tail_owner, tail_life)
            };
        """),
        f"let choose_first = {flag};",
        choice("packet", "packet", result="delivery"),
        "let LiveTail { owned_ptr, owned_allocation, owned_domain } = delivery;",
        "terminate(owned_ptr, owned_allocation, owned_domain);",
        cleanup("head_life", "head_loc", "head_owner"),
        "unit",
    ))
    head_some = "\n".join((
        "let OneBacking { allocation, raw } = first;",
        "let head_owner = allocation;",
        initialize("head_vacant", "head_life", "head_loc", 59),
        "match try_allocate_one<Cell>() {",
        "    None => {",
        indent(cleanup("head_life", "head_loc", "head_owner"), " " * 8),
        "        unit",
        "    },",
        "    Some(second) => {",
        indent(live_some, " " * 8),
        "    },",
        "}",
    ))
    live_main = (
        "fn main() -> unit {\n"
        "    match try_allocate_one<Cell>() {\n"
        "        None => { unit },\n"
        "        Some(first) => {\n"
        f"{indent(head_some, ' ' * 12)}\n"
        "        },\n"
        "    }\n"
        "}"
    )
    put(f"lt-same-{flag}", producer, terminal, live_main)

normal_application = "let picked = select_original(true, first, second);\n" + typed("picked", 37)
join_case = choice(raw("left") + "\nright", "right") + "\npicked"
put("neg-join-availability", selector(join_case), main(normal_application))
put("neg-exit-normal-available", selector(choice("right", "right") + "\npicked"), main(normal_application))
put("neg-exit-return-available", selector(selected(first_exit=True, no_second_release=True)), main(normal_application))
put("neg-exit-consumed", selector(choice(raw("right") + "\nlet previous = left;\nreturn left;", raw("left") + "\nright") + "\npicked"), main(normal_application))
put("neg-exit-scope", selector(selected()), main("let picked = select_original(true, first, second);\n" + typed("picked", 37, escape=True)))
put("neg-raw-cross-origin", main(block("""
    let OneBacking { allocation, raw } = first;
    let first_owner = allocation;
    let first_raw = raw;
    let OneBacking { allocation, raw } = second;
    deallocate(first_owner, raw);
""")))
put("neg-raw-no-full-claim", main(raw("first") + "\n" + block("""
    let OneBacking { allocation, raw } = second;
    let slot = into_slot<Cell>(raw);
    deallocate(allocation, slot);
""")))

invalid = "let choose_first = u8(5);\n"
invalid += choice(raw("second") + "\nfirst", raw("first") + "\nsecond")
invalid += "\n" + raw("picked")
put("evidence-output-check-negative", main(invalid))
