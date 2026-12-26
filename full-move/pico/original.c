/* The original under other names. */
#define phr_parse_request c_request
#define phr_parse_response c_response
#define phr_parse_headers c_headers
#define phr_decode_chunked c_chunked
#define phr_decode_chunked_is_in_data c_is_in_data
#include "upstream/picohttpparser.c"
