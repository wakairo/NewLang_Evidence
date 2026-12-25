"""Write bad / fixed / pank / pankbad versions of each upstream file into swap/<case>/."""
import subprocess, os
UP='/home/user/up/'; CO='/home/user/w/cores/c/'
def pre(repo,c,f): return subprocess.run(['git','--git-dir',f'{UP}{repo}.git','show',f'{c}~1:{f}'],capture_output=True,text=True,check=True).stdout
def post(repo,c,f): return subprocess.run(['git','--git-dir',f'{UP}{repo}.git','show',f'{c}:{f}'],capture_output=True,text=True,check=True).stdout
def sub(s,*prs):
    for a,b in prs:
        assert s.count(a)==1,(s.count(a),a); s=s.replace(a,b)
    return s
def put(case,name,s):
    d=f'swap/{case}'; os.makedirs(d,exist_ok=True); open(f'{d}/{name}.c','w').write(s)
inc=lambda c:f'#include "{CO}{c}.c"\n'
# 69
r,c,f='ul','9b71737','lib/match.c'; b=pre(r,c,f)
put('69','bad',b); put('69','fixed',post(r,c,f))
i=b.index('int match_fstype('); h=b[:i]
put('69','pank',h+inc('c69_ok')+'''int match_fstype(const char *type, const char *pattern)
{
	pk_c69_ok_type_11 t = { .tag = 1 }, p = { .tag = 1 };

	if (type) {
		t.tag = 2;
		t.some.data = (const uint8_t *) type;
		t.some.length = strlen(type);
	}
	if (pattern) {
		p.tag = 2;
		p.some.data = (const uint8_t *) pattern;
		p.some.length = strlen(pattern);
	}
	return pank_match_fstype(t, p);
}
''')
put('69','pankesc',h+inc('c69_esc1')+'''int match_fstype(const char *type, const char *pattern)
{
	pk_c69_esc1_read_span_type_6 t;
	pk_c69_esc1_type_11 p = { .tag = 1 };

	if (!pattern && !type)
		return 1;
	t.data = (const uint8_t *) type;
	t.length = strlen(type);
	if (pattern) {
		p.tag = 2;
		p.some.data = (const uint8_t *) pattern;
		p.some.length = strlen(pattern);
	}
	return pank_match_fstype(t, p);
}
''')
# 35
r,c,f='git','7d792a25','builtin/config.c'; b=pre(r,c,f); put('35','bad',b); put('35','fixed',post(r,c,f))
put('35','pank',sub(b,('static int format_config_expiry_date(',inc('c35_ok')+'''
static uint8_t kind_of_value(const char *value)
{
	pk_c35_ok_type_11 v = { .tag = 1 };

	if (value) {
		v.tag = 2;
		v.some.data = (const uint8_t *)value;
		v.some.length = strlen(value);
	}
	return pank_value_kind(v);
}

static int format_config_expiry_date('''),
('		if (parse_expiry_date(value_, &t))\n			return -1;\n','''		int errors = 0;
		switch (kind_of_value(value_)) {
		case 3: return -1;
		case 1: t = 0; break;
		case 2: t = TIME_MAX; break;
		default: t = approxidate_careful(value_, &errors);
		}
		if (errors)
			return -1;
'''),('		if (color_parse_quietly(value_, v) < 0)','		if (kind_of_value(value_) == 3 || color_parse_quietly(value_, v) < 0)')))
# 53 109 133 : all in one glib tree
r,c,f='glib','6adcca7','glib/gvarianttypeinfo.c'; F=post(r,'1564da9',f)
bad=sub(F,('  if (info->members == NULL || &info->members','  if (&info->members')); put('53','fixed',F); put('53','bad',bad)
put('53','pank',sub(bad,('static gboolean\ntuple_get_item (',inc('c53_ok')+'static gboolean\ntuple_get_item ('),('''  if (&info->members[info->n_members] == item)
    return FALSE;

  *d = item->type_info->alignment;
''','''  pk_c53_ok_read_span_type_11 members = { (const pk_c53_ok_type_11 *) info->members, info->n_members };
  pk_c53_ok_type_13 out;

  if (!pank_tuple_get_item (members, item - info->members, &out))
    return FALSE;

  item = (GVariantMemberInfo *) &info->members[item - info->members];
  g_assert ((gsize) item->type_info == out.f0);
  *d = item->type_info->alignment;
''')))
r,c,f='glib','c469fb0','glib/gtimezone.c'; F=post(r,'1564da9',f)
new='''  if (!parse_offset (&pos, &(tzr.dlt_offset)))
    {
      /* No daylight offset given, assume it's 1 hour earlier than standard */
      tzr.dlt_offset = tzr.std_offset - 3600;
    }
'''
bad=sub(F,(new,'''  parse_offset (&pos, &(tzr.dlt_offset));
  if (tzr.dlt_offset == 0)
    tzr.dlt_offset = tzr.std_offset - 3600;
''')); put('109','fixed',F); put('109','bad',bad)
d='static guint\nrules_from_identifier ('
put('109','pank',sub(F,(d,inc('c109_ok')+d),(new,'''  {
    pk_c109_ok_type_11 parsed = { .tag = 1 };
    if (parse_offset (&pos, &parsed.some))
      parsed.tag = 2;
    tzr.dlt_offset = pank_dlt_offset (parsed, tzr.std_offset);
  }
''')))
put('109','pankbad',sub(F,(d,inc('c109_bad')+d),(new,'''  parse_offset (&pos, &(tzr.dlt_offset));
  tzr.dlt_offset = pank_dlt_offset (tzr.dlt_offset, tzr.std_offset);
''')))
r,c,f='glib','67b614d','glib/gutf8.c'; F=post(r,'1564da9',f); k='g_utf8_get_char_validated ((const char*)iter,\n                                      (gssize) (stop - (const char *) iter)) < (gunichar)-2'
put('133','fixed',F); put('133','bad',sub(F,(k,k.replace('(gunichar)','(gunichar2)'))))
d='static const char *\nfind_valid_and_complete_utf8_sequence ('
for n,x in(('pank','c133_ok'),('pankbad','c133_bad')): put('133',n,sub(F,(d,inc(x)+d),(k,'pank_is_char ('+k[:-len(' < (gunichar)-2')]+')')))
# 71
r,c,f='cu','e7d10e5','src/fold.c'; b=pre(r,c,f); put('71','bad',b); put('71','fixed',post(r,c,f))
i=b.index('static size_t\nadjust_column ('); j=b.index('  return column;\n}\n',i)+len('  return column;\n}\n')
for n,x in(('pank','c71_ok'),('pankbad','c71_bad')): put('71',n,b[:i]+inc(x)+f'''
static size_t
adjust_column (size_t column, mcel_t g)
{{
  if (counting_mode == COUNT_BYTES)
    return column + g.len;
  size_t w = 1;
  if (counting_mode != COUNT_CHARACTERS
      && g.ch != '\\b' && g.ch != '\\r' && g.ch != '\\t')
    {{
      int width = c32width (g.ch);
      w = width < 0 ? 1 : width;
    }}
  pk_{x}_type_10 s = {{ last_character_width }};
  column = pank_adjust_column (&s, column,
                               g.ch == '\\b' || g.ch == '\\r' || g.ch == '\\t'
                               ? g.ch : 0, w);
  last_character_width = s.f0;
  return column;
}}
'''+b[j:])
# 31
r,c,f='ul','31f7718','misc-utils/namei.c'; b=pre(r,c,f); put('31','bad',b); put('31','fixed',post(r,c,f))
i=b.index('			int blanks = 1;\n'); j=b.index('			printf("%*s ", blanks, "");')
for n,x in(('pank','c31_ok'),('pankbad','c31_bad')): put('31',n,sub(b[:i]+'''			int blanks = pank_blanks(flags & NAMEI_MODES, flags & NAMEI_OWNERS,
					flags & NAMEI_VERTICAL, flags & NAMEI_CONTEXT,
					flags & NAMEI_OWNERS ? ucache->width : 0,
					flags & NAMEI_OWNERS ? gcache->width : 0,
					nm->level);
'''+b[j:],('static int\nprint_namei(',inc(x)+'static int\nprint_namei(')))
# 61
r,c,f='ul','5be88c6','term-utils/script-playutils.c'; b=pre(r,c,f); put('61','bad',b); put('61','fixed',post(r,c,f))
for n,x in(('pank','c61_ok'),('pankbad','c61_bad')): put('61',n,sub(b,('	assert(step->size);\n','	if (!pank_has_data(step->size))\n		return 0;\n'),('int replay_emit_step_data(',inc(x)+'int replay_emit_step_data(')))
# 87: leaks are fixed in both, as upstream did; only the clone differs
r,c,f='ul','0edc56e','text-utils/hexdump-parse.c'; b=pre(r,c,f); F=post(r,c,f); put('87','bad',b); put('87','fixed',F)
put('87','pank',sub(F,('static struct list_head *color_fmt(char *cfmt, int bcnt)\n{',inc('c87_ok')+'''
static char *clone_str(char *str, size_t range)
{
	pk_c87_ok_type_13 c = { range, { str, strlen(str) + 1 } };
	pk_c87_ok_type_12 r = pank_clone_text(&c);

	if (r.tag != 2)
		err(EXIT_FAILURE, "cannot allocate string");
	return r.some.data;
}

static struct list_head *color_fmt(char *cfmt, int bcnt)
{'''),('hc->str = hcnext->str ? xstrdup(hcnext->str) : NULL;','hc->str = hcnext->str ? clone_str(hcnext->str, hcnext->range) : NULL;')))
# 75
b=open('/home/user/w/dl/cu/src/ls.c').read() # 9.11 release: it has the bug, and the tree it builds in
F=sub(b,('      print_with_color = false;\n    }\n  else\n    {\n      /* Postprocess','      print_with_color = false;\n      return;\n    }\n  else\n    {\n      /* Postprocess')); put('75','bad',b); put('75','fixed',F)
i=b.index('  if (color_indicator[C_LINK].len == 6\n'); j=b.index('    color_symlink_as_referent = true;\n',i)+len('    color_symlink_as_referent = true;\n')
put('75','pank',sub(b[:i]+'''  char const *link = color_indicator[C_LINK].string;
  bool in_buf = (uintptr_t) link - (uintptr_t) color_buf < buf_size;
  nl_heap_array owner = { color_buf, buf_size };
  pk_c75_ok_type_12 out = { false };
  pk_c75_ok_type_11 kept
    = pank_finish (owner, state == PS_FAIL, in_buf ? link - color_buf : 0,
                   in_buf ? color_indicator[C_LINK].len : 0, &out);
  color_buf = kept.tag == 2 ? kept.some.data : NULL;
  if (out.f0)
    color_symlink_as_referent = true;
'''+b[j:],('      free (color_buf);\n',''),('  buf = color_buf = xstrdup (p);\n','  size_t buf_size = strlen (p) + 1;\n  buf = color_buf = xstrdup (p);\n'),('static void\nparse_ls_color (void)\n{',inc('c75_ok')+'\nstatic void\nparse_ls_color (void)\n{')))
