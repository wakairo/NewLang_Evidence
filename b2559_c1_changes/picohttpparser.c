/*
 * Copyright (c) 2009-2014 Kazuho Oku, Tokuhiro Matsuno, Daisuke Murase,
 *                         Shigeo Mitsunari
 *
 * The software is licensed under either the MIT License (below) or the Perl
 * license.
 *
 * Permission is hereby granted, free of charge, to any person obtaining a copy
 * of this software and associated documentation files (the "Software"), to
 * deal in the Software without restriction, including without limitation the
 * rights to use, copy, modify, merge, publish, distribute, sublicense, and/or
 * sell copies of the Software, and to permit persons to whom the Software is
 * furnished to do so, subject to the following conditions:
 *
 * The above copyright notice and this permission notice shall be included in
 * all copies or substantial portions of the Software.
 *
 * THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
 * IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
 * FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
 * AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
 * LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING
 * FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS
 * IN THE SOFTWARE.
 */

#include <assert.h>
#include <stdbool.h>
#include <stddef.h>
#include <string.h>
#include "picohttpparser.h"

/* some environments already have a globally included `likely` */
#ifndef likely
#if __GNUC__ >= 3
#define likely(x) __builtin_expect(!!(x), 1)
#else
#define likely(x) (x)
#endif
#endif

/*
 * How the head parser is organized
 *
 * Every read_xxx function takes the unread input, consumes one element of the grammar from its front, and returns PARSED,
 * MALFORMED or INCOMPLETE. The first result other than PARSED ends the parse and is what the caller of the library receives.
 * The input position is meaningful only after PARSED.
 *
 * Nothing is copied: every pointer handed to the caller points into the caller's buffer.
 */
enum { PARSED = 0, MALFORMED = -1, INCOMPLETE = -2 };

struct input {
    const char *pos; /* next unread byte; always pos <= end, and readable only while pos != end */
    const char *end;
};

static bool at_end(const struct input *in)
{
    return in->pos == in->end;
}

/* Bytes 0x80-0xff are not control characters, whether or not `char` is signed. Most bytes of a head are printable ASCII, and this
 * runs for each of them, so that case is decided first, by one comparison. */
static bool is_control(char c)
{
    unsigned char u = (unsigned char)c;

    if (likely((unsigned char)(u - 0x20) < 0x7f - 0x20))
        return false;
    return u < 0x20 || u == 0x7f;
}

static bool is_blank(char c)
{
    return c == ' ' || c == '\t';
}

static bool is_newline_start(char c)
{
    return c == '\r' || c == '\n';
}

/* `tchar` of RFC 7230 section 3.2.6: the characters allowed in methods and header names */
static const bool token_chars[256] = {
    ['!'] = 1, ['#'] = 1, ['$'] = 1, ['%'] = 1, ['&'] = 1, ['\''] = 1, ['*'] = 1, ['+'] = 1,
    ['-'] = 1, ['.'] = 1, ['^'] = 1, ['_'] = 1, ['`'] = 1, ['|'] = 1,  ['~'] = 1,

    ['0'] = 1, ['1'] = 1, ['2'] = 1, ['3'] = 1, ['4'] = 1, ['5'] = 1,  ['6'] = 1, ['7'] = 1,
    ['8'] = 1, ['9'] = 1,

    ['A'] = 1, ['B'] = 1, ['C'] = 1, ['D'] = 1, ['E'] = 1, ['F'] = 1,  ['G'] = 1, ['H'] = 1,
    ['I'] = 1, ['J'] = 1, ['K'] = 1, ['L'] = 1, ['M'] = 1, ['N'] = 1,  ['O'] = 1, ['P'] = 1,
    ['Q'] = 1, ['R'] = 1, ['S'] = 1, ['T'] = 1, ['U'] = 1, ['V'] = 1,  ['W'] = 1, ['X'] = 1,
    ['Y'] = 1, ['Z'] = 1,

    ['a'] = 1, ['b'] = 1, ['c'] = 1, ['d'] = 1, ['e'] = 1, ['f'] = 1,  ['g'] = 1, ['h'] = 1,
    ['i'] = 1, ['j'] = 1, ['k'] = 1, ['l'] = 1, ['m'] = 1, ['n'] = 1,  ['o'] = 1, ['p'] = 1,
    ['q'] = 1, ['r'] = 1, ['s'] = 1, ['t'] = 1, ['u'] = 1, ['v'] = 1,  ['w'] = 1, ['x'] = 1,
    ['y'] = 1, ['z'] = 1,
};

/* CRLF, or a bare LF */
static int read_newline(struct input *in)
{
    if (at_end(in))
        return INCOMPLETE;
    if (*in->pos == '\r') {
        ++in->pos;
        if (at_end(in))
            return INCOMPLETE;
    }
    if (*in->pos != '\n')
        return MALFORMED;
    ++in->pos;
    return PARSED;
}

/* zero or more spaces; something must follow them */
static int read_spaces(struct input *in)
{
    while (!at_end(in)) {
        if (*in->pos != ' ')
            return PARSED;
        ++in->pos;
    }
    return INCOMPLETE;
}

/* a possibly empty token, up to but not including `delimiter`; PARSED guarantees that the delimiter is there */
static int read_token(struct input *in, char delimiter, const char **token, size_t *token_len)
{
    const char *pos = in->pos;

    while (pos != in->end && *pos != delimiter) {
        if (!token_chars[(unsigned char)*pos])
            return MALFORMED;
        ++pos;
    }
    if (pos == in->end)
        return INCOMPLETE;
    *token = in->pos;
    *token_len = pos - in->pos;
    in->pos = pos;
    return PARSED;
}

/* a possibly empty request-target, up to but not including the space; PARSED guarantees that the space is there */
static int read_request_target(struct input *in, const char **target, size_t *target_len)
{
    const char *pos = in->pos;

    while (pos != in->end && *pos != ' ') {
        if (is_control(*pos))
            return MALFORMED;
        ++pos;
    }
    if (pos == in->end)
        return INCOMPLETE;
    *target = in->pos;
    *target_len = pos - in->pos;
    in->pos = pos;
    return PARSED;
}

/* the rest of the line and its newline; `line` does not include the newline, and is set only when PARSED */
static int read_line(struct input *in, const char **line, size_t *line_len)
{
    const char *start = in->pos, *pos = start;
    int r;

    while (pos != in->end && (!is_control(*pos) || *pos == '\t'))
        ++pos;
    in->pos = pos;
    if ((r = read_newline(in)) != PARSED)
        return r;
    *line = start;
    *line_len = pos - start;
    return PARSED;
}

/* "HTTP/1." and one digit; PARSED guarantees that one more byte follows */
static int read_http_version(struct input *in, int *minor_version)
{
    static const char prefix[] = {'H', 'T', 'T', 'P', '/', '1', '.'};
    char digit;

    if ((size_t)(in->end - in->pos) < sizeof(prefix) + 2)
        return INCOMPLETE;
    if (memcmp(in->pos, prefix, sizeof(prefix)) != 0)
        return MALFORMED;
    digit = in->pos[sizeof(prefix)];
    if (digit < '0' || '9' < digit)
        return MALFORMED;
    *minor_version = digit - '0';
    in->pos += sizeof(prefix) + 1;
    return PARSED;
}

/* 100 to 599, added to `status` digit by digit; as with the version, one more byte must follow */
static int read_status_code(struct input *in, int *status)
{
    int place;

    if (in->end - in->pos < 4)
        return INCOMPLETE;
    if (*in->pos < '1' || '5' < *in->pos)
        return MALFORMED;
    for (place = 100; place != 0; place /= 10) {
        if (*in->pos < '0' || '9' < *in->pos)
            return MALFORMED;
        *status += place * (*in->pos - '0');
        ++in->pos;
    }
    return PARSED;
}

/* one header line; with `may_continue`, a line that starts with a blank continues the value of the previous header */
static int read_header(struct input *in, bool may_continue, struct phr_header *header)
{
    int r;

    if (may_continue && is_blank(*in->pos)) {
        header->name = NULL;
        header->name_len = 0;
    } else {
        /* A space before the colon is an error, not something to skip. See
         * http://www.mozilla.org/security/announce/2006/mfsa2006-33.html */
        if ((r = read_token(in, ':', &header->name, &header->name_len)) != PARSED)
            return r;
        if (header->name_len == 0)
            return MALFORMED;
        ++in->pos; /* the colon */
        while (!at_end(in) && is_blank(*in->pos))
            ++in->pos;
    }

    if ((r = read_line(in, &header->value, &header->value_len)) != PARSED)
        return r;
    while (header->value_len != 0 && is_blank(header->value[header->value_len - 1]))
        --header->value_len;
    return PARSED;
}

/* header lines up to and including the empty line; `num_headers` counts the complete ones, also when the result is not PARSED */
static int read_headers(struct input *in, struct phr_header *headers, size_t *num_headers, size_t max_headers)
{
    int r;

    for (*num_headers = 0;; ++*num_headers) {
        if (at_end(in))
            return INCOMPLETE;
        if (is_newline_start(*in->pos))
            return read_newline(in);
        if (*num_headers == max_headers)
            return MALFORMED;
        if ((r = read_header(in, *num_headers != 0, &headers[*num_headers])) != PARSED)
            return r;
    }
}

/* Looks for the empty line that ends the head, without consuming anything. When the caller has already tried with the first
 * `last_len` bytes, only the new bytes are looked at, so that a head sent byte by byte (slowloris) is not parsed again and again.
 * The empty line may have begun in the last three bytes of the previous attempt. */
static int check_head_is_complete(struct input in, size_t last_len)
{
    int newlines = 0, r;

    if (last_len > 3)
        in.pos += last_len - 3;
    while (newlines != 2) {
        if (at_end(&in))
            return INCOMPLETE;
        if (is_newline_start(*in.pos)) {
            if ((r = read_newline(&in)) != PARSED)
                return r;
            ++newlines;
        } else {
            ++in.pos;
            newlines = 0;
        }
    }
    return PARSED;
}

int phr_parse_request(const char *buf, size_t len, const char **method, size_t *method_len, const char **path, size_t *path_len,
                      int *minor_version, struct phr_header *headers, size_t *num_headers, size_t last_len)
{
    struct input in = {buf, buf + len};
    size_t max_headers = *num_headers;
    int r;

    *method = NULL;
    *method_len = 0;
    *path = NULL;
    *path_len = 0;
    *minor_version = -1;
    *num_headers = 0;

    if (last_len != 0 && (r = check_head_is_complete(in, last_len)) != PARSED)
        return r;

    /* skip first empty line (some clients add CRLF after POST content) */
    if (at_end(&in))
        return INCOMPLETE;
    if (is_newline_start(*in.pos) && (r = read_newline(&in)) != PARSED)
        return r;

    if ((r = read_token(&in, ' ', method, method_len)) != PARSED)
        return r;
    if ((r = read_spaces(&in)) != PARSED)
        return r;
    if ((r = read_request_target(&in, path, path_len)) != PARSED)
        return r;
    if ((r = read_spaces(&in)) != PARSED)
        return r;
    if (*method_len == 0 || *path_len == 0)
        return MALFORMED;
    if ((r = read_http_version(&in, minor_version)) != PARSED)
        return r;
    if ((r = read_newline(&in)) != PARSED)
        return r;
    if ((r = read_headers(&in, headers, num_headers, max_headers)) != PARSED)
        return r;

    return (int)(in.pos - buf);
}

int phr_parse_response(const char *buf, size_t len, int *minor_version, int *status, const char **msg, size_t *msg_len,
                       struct phr_header *headers, size_t *num_headers, size_t last_len)
{
    struct input in = {buf, buf + len};
    size_t max_headers = *num_headers;
    int r;

    *minor_version = -1;
    *status = 0;
    *msg = NULL;
    *msg_len = 0;
    *num_headers = 0;

    if (last_len != 0 && (r = check_head_is_complete(in, last_len)) != PARSED)
        return r;

    if ((r = read_http_version(&in, minor_version)) != PARSED)
        return r;
    if (*in.pos != ' ')
        return MALFORMED;
    if ((r = read_spaces(&in)) != PARSED)
        return r;
    if ((r = read_status_code(&in, status)) != PARSED)
        return r;

    /* the rest of the line is empty, or spaces and the reason phrase */
    if ((r = read_line(&in, msg, msg_len)) != PARSED)
        return r;
    if (*msg_len != 0 && **msg != ' ')
        return MALFORMED;
    while (*msg_len != 0 && **msg == ' ') {
        ++*msg;
        --*msg_len;
    }

    if ((r = read_headers(&in, headers, num_headers, max_headers)) != PARSED)
        return r;

    return (int)(in.pos - buf);
}

int phr_parse_headers(const char *buf, size_t len, struct phr_header *headers, size_t *num_headers, size_t last_len)
{
    struct input in = {buf, buf + len};
    size_t max_headers = *num_headers;
    int r;

    *num_headers = 0;

    if (last_len != 0 && (r = check_head_is_complete(in, last_len)) != PARSED)
        return r;
    if ((r = read_headers(&in, headers, num_headers, max_headers)) != PARSED)
        return r;

    return (int)(in.pos - buf);
}

/* What the next byte of the chunked body belongs to. Chunks need CRLF; a trailer line may also end with a bare LF. */
enum {
    CHUNKED_IN_CHUNK_SIZE,
    CHUNKED_IN_CHUNK_EXT, /* from the end of the size to the CR */
    CHUNKED_IN_CHUNK_HEADER_EXPECT_LF,
    CHUNKED_IN_CHUNK_DATA, /* bytes_left_in_chunk != 0 */
    CHUNKED_IN_CHUNK_DATA_EXPECT_CR,
    CHUNKED_IN_CHUNK_DATA_EXPECT_LF,
    CHUNKED_IN_TRAILERS_LINE_HEAD,
    CHUNKED_IN_TRAILERS_LINE_MIDDLE
};

static int decode_hex(char c)
{
    if ('0' <= c && c <= '9')
        return c - '0';
    if ('A' <= c && c <= 'F')
        return c - 'A' + 0xa;
    if ('a' <= c && c <= 'f')
        return c - 'a' + 0xa;
    return -1;
}

ssize_t phr_decode_chunked(struct phr_chunked_decoder *decoder, char *buf, size_t *bufsz)
{
    /* buf[0, dst) is decoded data and buf[src, len) is unread input; always dst <= src <= len */
    size_t dst = 0, src = 0, len = *bufsz;
    ssize_t ret = INCOMPLETE;
    struct phr_chunked_decoder d = *decoder; /* a copy that writes to `buf` cannot alias */

    d._total_read += len;

    /* every turn either consumes input or moves on to the next state */
    while (ret == INCOMPLETE && src != len) {
        const char c = buf[src];
        switch (d._state) {
        case CHUNKED_IN_CHUNK_SIZE: {
            int digit = decode_hex(c);
            if (digit == -1) {
                /* only a blank, an extension or the end of the line may follow the size */
                if (d._hex_count == 0 || !(is_blank(c) || c == ';' || is_newline_start(c))) {
                    ret = MALFORMED;
                } else {
                    d._hex_count = 0;
                    d._state = CHUNKED_IN_CHUNK_EXT;
                }
            } else if (d._hex_count == sizeof(size_t) * 2) {
                ret = MALFORMED; /* the size does not fit in size_t */
            } else {
                d.bytes_left_in_chunk = d.bytes_left_in_chunk * 16 + digit;
                ++d._hex_count;
                ++src;
            }
            break;
        }
        case CHUNKED_IN_CHUNK_EXT:
            /* RFC 7230 A.2 "Line folding in chunk extensions is disallowed" */
            if (c == '\n') {
                ret = MALFORMED;
            } else {
                ++src;
                if (c == '\r')
                    d._state = CHUNKED_IN_CHUNK_HEADER_EXPECT_LF;
            }
            break;
        case CHUNKED_IN_CHUNK_HEADER_EXPECT_LF:
            if (c != '\n') {
                ret = MALFORMED;
            } else {
                ++src;
                if (d.bytes_left_in_chunk != 0)
                    d._state = CHUNKED_IN_CHUNK_DATA;
                else if (d.consume_trailer)
                    d._state = CHUNKED_IN_TRAILERS_LINE_HEAD;
                else
                    ret = len - src;
            }
            break;
        case CHUNKED_IN_CHUNK_DATA: {
            size_t n = len - src;
            if (n > d.bytes_left_in_chunk)
                n = d.bytes_left_in_chunk;
            if (dst != src)
                memmove(buf + dst, buf + src, n);
            src += n;
            dst += n;
            d.bytes_left_in_chunk -= n;
            if (d.bytes_left_in_chunk == 0)
                d._state = CHUNKED_IN_CHUNK_DATA_EXPECT_CR;
            break;
        }
        case CHUNKED_IN_CHUNK_DATA_EXPECT_CR:
            if (c != '\r') {
                ret = MALFORMED;
            } else {
                ++src;
                d._state = CHUNKED_IN_CHUNK_DATA_EXPECT_LF;
            }
            break;
        case CHUNKED_IN_CHUNK_DATA_EXPECT_LF:
            if (c != '\n') {
                ret = MALFORMED;
            } else {
                ++src;
                d._state = CHUNKED_IN_CHUNK_SIZE;
            }
            break;
        case CHUNKED_IN_TRAILERS_LINE_HEAD:
            ++src;
            if (c == '\n')
                ret = len - src; /* the empty line */
            else if (c != '\r')
                d._state = CHUNKED_IN_TRAILERS_LINE_MIDDLE;
            break;
        case CHUNKED_IN_TRAILERS_LINE_MIDDLE:
            ++src;
            if (c == '\n')
                d._state = CHUNKED_IN_TRAILERS_LINE_HEAD;
            break;
        default:
            assert(false && "decoder is corrupt");
            ret = MALFORMED;
        }
    }

    /* leave the undecoded bytes right after the decoded data */
    if (dst != src)
        memmove(buf + dst, buf + src, len - src);
    *bufsz = dst;

    /* give up on a body that is mostly chunked encoding: at least 100 KB of it, and less than a quarter of the input is data */
    if (ret == INCOMPLETE) {
        d._total_overhead += len - dst;
        if (d._total_overhead >= 102400 && d._total_read - d._total_overhead < d._total_read / 4)
            ret = MALFORMED;
    }
    *decoder = d;
    return ret;
}

int phr_decode_chunked_is_in_data(struct phr_chunked_decoder *decoder)
{
    return decoder->_state == CHUNKED_IN_CHUNK_DATA;
}
