/* The functions of picohttpparser.h, from C to the Pank library. Pank gives places in
 * the input, and only this file makes pointers of them, with the input of the same call. */
#include <stdint.h>
#include "phr_out.h"
#include "pank.h"
#define TEXT(buf) ((const uint8_t *)((buf) ? (buf) : ""))
enum phr_places { AT, NUM_HEADERS, METHOD_SET, METHOD, METHOD_LEN, PATH_SET, PATH, PATH_LEN, MSG_SET, MSG, MSG_LEN, PLACES };
enum { MINOR, STATUS, NUMBERS };
enum { REQUEST, RESPONSE, HEADERS };
/* 1 for a character of a token. */
static const uint8_t token_chars[257] =
	"\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0"
	"\0\1\0\1\1\1\1\1\0\0\1\1\0\1\1\0\1\1\1\1\1\1\1\1\1\1\0\0\0\0\0\0"
	"\0\1\1\1\1\1\1\1\1\1\1\1\1\1\1\1\1\1\1\1\1\1\1\1\1\1\1\0\0\0\1\1"
	"\1\1\1\1\1\1\1\1\1\1\1\1\1\1\1\1\1\1\1\1\1\1\1\1\1\1\1\0\1\0\1\0"
	"\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0"
	"\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0"
	"\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0"
	"\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0";
static inline int parse(uint8_t kind, const char *buf, size_t len, struct phr_header *headers, size_t *num_headers, size_t last_len,
                        size_t *place, int32_t *number)
{
	struct phr_out out = {headers, buf};
	int r = phr_parse_pk(kind, TEXT(buf), len, last_len, token_chars, &out, *num_headers, place, number);
	*num_headers = place[NUM_HEADERS];
	return r ? r : (int)place[AT];
}
int phr_parse_request(const char *buf, size_t len, const char **method, size_t *method_len, const char **path, size_t *path_len,
                      int *minor_version, struct phr_header *headers, size_t *num_headers, size_t last_len)
{
	size_t p[PLACES] = {0};
	int32_t n[NUMBERS] = {0};
	int r = parse(REQUEST, buf, len, headers, num_headers, last_len, p, n);
	*method = p[METHOD_SET] ? buf + p[METHOD] : NULL;
	*method_len = p[METHOD_LEN];
	*path = p[PATH_SET] ? buf + p[PATH] : NULL;
	*path_len = p[PATH_LEN];
	*minor_version = n[MINOR];
	return r;
}
int phr_parse_response(const char *buf, size_t len, int *minor_version, int *status, const char **msg, size_t *msg_len,
                       struct phr_header *headers, size_t *num_headers, size_t last_len)
{
	size_t p[PLACES] = {0};
	int32_t n[NUMBERS] = {0};
	int r = parse(RESPONSE, buf, len, headers, num_headers, last_len, p, n);
	*minor_version = n[MINOR];
	*status = n[STATUS];
	*msg = p[MSG_SET] ? buf + p[MSG] : NULL;
	*msg_len = p[MSG_LEN];
	return r;
}
int phr_parse_headers(const char *buf, size_t len, struct phr_header *headers, size_t *num_headers, size_t last_len)
{
	size_t p[PLACES] = {0};
	int32_t n[NUMBERS] = {0};
	return parse(HEADERS, buf, len, headers, num_headers, last_len, p, n);
}
ssize_t phr_decode_chunked(struct phr_chunked_decoder *d, char *buf, size_t *bufsz)
{
	uint8_t none = 0;
	size_t size = 0, rest = 0;
	int r = phr_decode_pk(buf ? (uint8_t *)buf : &none, *bufsz, &d->bytes_left_in_chunk, d->consume_trailer != 0,
	                      (uint8_t *)&d->_hex_count, (uint8_t *)&d->_state, &d->_total_read, &d->_total_overhead, &size, &rest);
	*bufsz = size;
	return r ? r : (ssize_t)rest;
}
int phr_decode_chunked_is_in_data(struct phr_chunked_decoder *d) { return phr_is_in_data_pk((uint8_t)d->_state); }
