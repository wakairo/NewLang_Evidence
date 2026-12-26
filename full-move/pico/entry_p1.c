/* The functions of picohttpparser.h, from C to the Pank library. */
#include <stdint.h>
#include "phr_out.h"
#include "pank.h"
#define TEXT(buf) ((const uint8_t *)((buf) ? (buf) : ""))
int phr_parse_request(const char *buf, size_t len, const char **method, size_t *method_len, const char **path, size_t *path_len,
                      int *minor_version, struct phr_header *headers, size_t *num_headers, size_t last_len)
{
	struct phr_out out = {headers, buf};
	bool ms = false, ps = false;
	size_t at = 0, n = 0, m = 0, ml = 0, p = 0, pl = 0;
	int32_t minor = 0;
	int r = phr_parse_request_pk(TEXT(buf), len, last_len, *num_headers, &out, &n, &at, &ms, &m, &ml, &ps, &p, &pl, &minor);
	*method = ms ? buf + m : NULL;
	*method_len = ml;
	*path = ps ? buf + p : NULL;
	*path_len = pl;
	*minor_version = minor;
	*num_headers = n;
	return r ? r : (int)at;
}
int phr_parse_response(const char *buf, size_t len, int *minor_version, int *status, const char **msg, size_t *msg_len,
                       struct phr_header *headers, size_t *num_headers, size_t last_len)
{
	struct phr_out out = {headers, buf};
	bool ms = false;
	size_t at = 0, n = 0, m = 0, ml = 0;
	int32_t minor = 0, st = 0;
	int r = phr_parse_response_pk(TEXT(buf), len, last_len, *num_headers, &out, &n, &at, &minor, &st, &ms, &m, &ml);
	*minor_version = minor;
	*status = st;
	*msg = ms ? buf + m : NULL;
	*msg_len = ml;
	*num_headers = n;
	return r ? r : (int)at;
}
int phr_parse_headers(const char *buf, size_t len, struct phr_header *headers, size_t *num_headers, size_t last_len)
{
	struct phr_out out = {headers, buf};
	size_t at = 0, n = 0;
	int r = phr_parse_headers_pk(TEXT(buf), len, last_len, *num_headers, &out, &n, &at);
	*num_headers = n;
	return r ? r : (int)at;
}
ssize_t phr_decode_chunked(struct phr_chunked_decoder *d, char *buf, size_t *bufsz)
{
	uint8_t none = 0;
	size_t n = 0, rest = 0;
	int r = phr_decode_chunked_pk(buf ? (uint8_t *)buf : &none, *bufsz, &d->bytes_left_in_chunk, d->consume_trailer != 0,
	                              (uint8_t *)&d->_hex_count, (uint8_t *)&d->_state, &n, &rest);
	*bufsz = n;
	return r ? r : (ssize_t)rest;
}
int phr_decode_chunked_is_in_data(struct phr_chunked_decoder *d) { return phr_decode_chunked_is_in_data_pk((uint8_t)d->_state); }
