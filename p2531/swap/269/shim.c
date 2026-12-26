size_t mbs_nwidth(const char *buf, size_t bufsz)
{
	mbstate_t st = { 0 };

	return buf ? mbs_nwidth_core((const uint8_t *) buf, bufsz, &st) : 0;
}
//
size_t mbs_safe_nwidth(const char *buf, size_t bufsz, size_t *sz)
{
	mbstate_t st = { 0 };
	size_t width = 0, bytes = 0;

	if (buf)
		width = mbs_safe_nwidth_core((const uint8_t *) buf, bufsz, &st, &bytes);
	if (sz)
		*sz = bytes;
	return width;
}
//
static char *encode(const char *s, size_t *width, char *buf, size_t bufsiz, const char *keep, bool all)
{
	size_t sz = s ? strlen(s) : 0;
	mbstate_t st = { 0 };

	if (!sz || !buf || !bufsiz)
		return NULL;
	memset(buf, 0, bufsiz);
	*width = mbs_encode_core((const uint8_t *) s, sz, (uint8_t *) buf, bufsiz,
				 (const uint8_t *) keep, strlen(keep), all, &st);
	return buf;
}

char *mbs_safe_encode_to_buffer(const char *s, size_t *width, char *buf, size_t bufsiz, const char *safechars)
{
	return encode(s, width, buf, bufsiz, safechars ? safechars : "", true);
}
//
char *mbs_invalid_encode_to_buffer(const char *s, size_t *width, char *buf, size_t bufsiz)
{
	return encode(s, width, buf, bufsiz, "", false);
}
