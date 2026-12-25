"""元のファイルに、生成した入口の呼び出しを入れる。python3 apply.py CASE < 元のC > 差し替えたC"""
import sys
n=sys.argv[1]; s=sys.stdin.read()
def sub(a,b):
    global s
    assert s.count(a)==1,(n,s.count(a),a[:80]); s=s.replace(a,b)
def cut(a,b,new,keep_end=False):
    global s
    i=s.index(a); j=s.index(b,i)+(0 if keep_end else len(b)); s=s[:i]+new+s[j:]
def inc(): # 最後の先頭側 #include の後ろ
    global s
    L=s.split('\n'); k=max(i for i,l in enumerate(L[:250]) if l.startswith('#include') and l.rstrip().endswith(('.h"','.h>')))
    L.insert(k+1,f'#include "c{n}.h"'); s='\n'.join(L)
if n=='31':
    cut('			int blanks = 1;\n','			printf("%*s ", blanks, "");','''			int blanks = blanks_core(flags & NAMEI_MODES, flags & NAMEI_OWNERS,
					flags & NAMEI_VERTICAL, flags & NAMEI_CONTEXT,
					flags & NAMEI_OWNERS ? ucache->width : 0,
					flags & NAMEI_OWNERS ? gcache->width : 0,
					nm->level);
'''.replace('blanks_core','blanks'),True); s=s.replace('int blanks = blanks(','int width = blanks(').replace('printf("%*s ", blanks, "");','printf("%*s ", width, "");',1); inc()
if n=='61':
    cut('	assert(step->size);\n','\n','	if (!has_data(step->size))\n		return 0;\n') if '	assert(step->size);\n' in s else sub('	if (!step->size)\n','	if (!has_data(step->size))\n'); inc()
if n=='69':
    i=s.index('int match_fstype('); s=s[:i]+'int match_fstype(const char *type, const char *pattern)\n{\n	return match_fstype_core(type, pattern);\n}\n'; inc()
if n=='71':
    cut('static size_t\nadjust_column (','  return column;\n}\n','''static size_t
adjust_column (size_t column, mcel_t g)
{
  if (counting_mode == COUNT_BYTES)
    return column + g.len;
  bool control = g.ch == '\\b' || g.ch == '\\r' || g.ch == '\\t';
  size_t w = 1;
  if (counting_mode != COUNT_CHARACTERS && !control)
    {
      int width = c32width (g.ch);
      w = width < 0 ? 1 : width;
    }
  size_t last = last_character_width;
  column = adjust_column_core (&last, column, control ? g.ch : 0, w);
  last_character_width = last;
  return column;
}
'''); inc()
if n=='163':
    s=s.replace('if (single_byte && wide_char <= UCHAR_MAX)','if (single_byte)')
    sub('''                  if (single_byte)
                    {
                      linepos += wc_isprint[wide_char];
                      in_word2 = !wc_isspace[wide_char];
''','''                  bool prints = false, in_word_core = false;
                  if (byte_class (wc_isprint, wc_isspace, wide_char, single_byte,
                                  &prints, &in_word_core))
                    {
                      linepos += prints;
                      in_word2 = in_word_core;
'''); inc()
if n=='187':
    cut('                          column += c32width (g.ch);\n','                              continue;\n                            }\n','''                          size_t filled = pending, reached = column;
                          uint8_t did
                            = blank_core (&filled, &reached, (uint8_t *) pending_blank,
                                     max_column_width * MB_CUR_MAX,
                                     (uint8_t const *) mbbuf_char_offset (&mbbuf, g),
                                     g.len, c32width (g.ch), next_tab_column,
                                     prev_blank);
                          pending = filled;
                          column = reached;
                          if (did >= 2)
                            error (EXIT_FAILURE, 0, _("input line is too long"));
                          if (did == 0)
                            {
                              if (column == next_tab_column)
                                one_blank_before_tab_stop = true;
                              prev_blank = true;
                              continue;
                            }
'''); inc()
if n=='307':
    d='enum { PRIMES_PTAB_ENTRIES = countof (primes_ptab) - 8 + 1 };\n'
    sub(d,d+'static_assert (countof (primes_ptab) == 675 && PRIMES_PTAB_ENTRIES == 668);\n')
    k='      if (PRIMES_PTAB_ENTRIES <= i + 8)\n        break;\n'; s=s.replace(k,'')
    sub('      int_least32_t p = primes_ptab[i + 8];\n      if (p * p > t0)\n','      if (past_root (primes_ptab, i, t0))\n'); inc()
if n=='195':
    d='void promisor_remote_reply('; i=s.index(d); k='	if (!the_repository->gitdir) {\n'
    if k in s[i:]: s=s[:i]+s[i:].replace(k,'	if (!reply(the_repository->gitdir)) {\n',1)
    else:
        j=s.index('\tfilter_promisor_remote(the_repository, &accepted_remotes, info);\n',i)
        s=s[:j]+'	if (!reply(the_repository->gitdir)) {\n		if (accepted_out)\n			*accepted_out = NULL;\n		return;\n	}\n'+s[j:]
    inc()
if n=='133':
    k='g_utf8_get_char_validated ((const char*)iter,\n                                      (gssize) (stop - (const char *) iter)) < (gunichar)-2'
    sub(k,'is_char ('+k[:-len(' < (gunichar)-2')]+')'); inc()
if n=='35':
    sub('		if (!value_ || parse_expiry_date(value_, &t))\n			return -1;\n','''		int errors = 0;
		switch (value_kind(value_)) {
		case 3: return -1;
		case 1: t = 0; break;
		case 2: t = TIME_MAX; break;
		default: t = approxidate_careful(value_, &errors);
		}
		if (errors)
			return -1;
''')
    sub('!value_ || color_parse_quietly','value_kind(value_) == 3 || color_parse_quietly'); inc()
if n=='109':
    sub('''  if (!parse_offset (&pos, &(tzr.dlt_offset)))
    {
      /* No daylight offset given, assume it's 1 hour earlier than standard */
      tzr.dlt_offset = tzr.std_offset - 3600;
    }
''','''  {
    gint32 parsed;
    tzr.dlt_offset = dlt_offset (parse_offset (&pos, &parsed) ? &parsed : NULL, tzr.std_offset);
  }
'''); sub('#include "gtimezone.h"\n','#include "gtimezone.h"\n#include "c109.h"\n')
if n=='245':
    sub('''		if (!it) {
			if (revs->ignore_missing)
				return 0;
			if (revs->do_not_die_on_missing_objects)
				return 0;
			return -1;
		}
		if (it->type != OBJ_TAG)
			break;
''','''		{
			uint32_t type = it ? it->type : 0;
			uint32_t next = peel(it ? &type : NULL, revs->ignore_missing,
					     revs->do_not_die_on_missing_objects);
			if (next == 0)
				return 0;
			if (next == 2)
				return -1;
			if (next == 3)
				break;
		}
'''); inc()
sys.stdout.write(s)
