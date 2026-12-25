"""Second batch. Same helpers as swap.py."""
import re
src=open('swap.py').read(); exec(src[:src.index('# 69')])
CO2='/home/user/w/cores2/c/'; inc=lambda c:f'#include "{CO2}{c}.c"\n'
T='22350f07'
# 195: the fix, applied to the newer tree
b=post('git',T,'promisor-remote.c'); d='void promisor_remote_reply('; i=b.index(d); j=b.index('\tfilter_promisor_remote(the_repository, &accepted_remotes, info);\n',i)
put('195','bad',b)
g='''	if (%s) {
		if (accepted_out)
			*accepted_out = NULL;
		return;
	}
'''
put('195','fixed',b[:j]+g%'!the_repository->gitdir'+b[j:])
put('195','pank',b[:i]+inc('d195_ok')+'''
static _Bool can_store(const char *gitdir)
{
	pk_d195_ok_type_11 d = { .tag = 1 };
	if (gitdir) {
		d.tag = 2;
		d.some.data = (const uint8_t *)gitdir;
		d.some.length = strlen(gitdir);
	}
	return pank_reply(d);
}

'''+b[i:j]+g%'!can_store(the_repository->gitdir)'+b[j:])
# 245
F=post('git',T,'revision.c')
new='''		if (!it) {
			if (revs->ignore_missing)
				return 0;
			if (revs->do_not_die_on_missing_objects)
				return 0;
			return -1;
		}
'''
put('245','fixed',F); put('245','bad',sub(F,(new,'		if (!it && revs->ignore_missing)\n			return 0;\n')))
k=F.index('static int add_parents_only(')
P=F[:k]+inc('d245_ok')+F[k:]
put('245','pank',sub(P,(new+'		if (it->type != OBJ_TAG)\n			break;\n','''		{
			pk_d245_ok_type_11 kind = { .tag = 1 };
			uint32_t next;
			if (it) {
				kind.tag = 2;
				kind.some = it->type;
			}
			next = pank_peel(kind, revs->ignore_missing,
					 revs->do_not_die_on_missing_objects);
			if (next == 0)
				return 0;
			if (next == 2)
				return -1;
			if (next == 3)
				break;
		}
''')))
# 307: 9.11 release file, with the upstream fix applied
b=open('/home/user/w/dl/cu/src/factor.c').read()
r='      int_least32_t p = primes_ptab[i + 8];\n      if (p * p > t0)\n        break;\n'
put('307','bad',b); put('307','fixed',sub(b,(r,'      if (PRIMES_PTAB_ENTRIES <= i + 8)\n        break;\n'+r)))
d='enum { PRIMES_PTAB_ENTRIES = countof (primes_ptab) - 8 + 1 };\n'
put('307','pank',sub(b,(d,d+'static_assert (countof (primes_ptab) == 675 && PRIMES_PTAB_ENTRIES == 668);\n'+inc('d307_ok')),(r,'''      if (pank_past_root ((pk_d307_ok_type_13 const *) primes_ptab, i, t0))
        break;
''')))
# 187
b=pre('cu','4ade9cf','src/unexpand.c')
k='if (! (prev_blank && column == next_tab_column))'
put('187','bad',b); put('187','fixed',sub(b,(k,k.replace('==','>='))))
i=b.index('                          column += c32width (g.ch);\n'); j=b.index('                              continue;\n                            }\n',i)+len('                              continue;\n                            }\n')
for n,x in(('pank','d187_ok_check'),('pankbad','d187_bad_check')): put('187',n,sub(b[:i]+f'''                          pk_{x}_type_12 st = {{ pending, column }};
                          pk_{x}_write_span_type_6 place
                            = {{ (uint8_t *) pending_blank, max_column_width * MB_CUR_MAX }};
                          pk_{x}_read_span_type_6 ch
                            = {{ (uint8_t const *) mbbuf_char_offset (&mbbuf, g), g.len }};
                          uint8_t did = pank_blank (&st, place, ch, c32width (g.ch),
                                                    next_tab_column, prev_blank);
                          column = st.f1;
                          pending = st.f0;
                          if (did >= 2)
                            error (EXIT_FAILURE, 0, _("input line is too long"));
                          if (did == 0)
                            {{
                              if (column == next_tab_column)
                                one_blank_before_tab_stop = true;
                              prev_blank = true;
                              continue;
                            }}
'''+b[j:],('\nstatic void\nunexpand (void)\n{','\n'+inc(x)+'static void\nunexpand (void)\n{')))
