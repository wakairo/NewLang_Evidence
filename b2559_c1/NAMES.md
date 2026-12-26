# 名前の対応（C0 から C1）

| C0 | C1 |
| --- | --- |
| `parse_token` | `read_token` |
| `ADVANCE_TOKEN` | `read_request_target` |
| `get_token_to_eol` | `read_line` |
| `parse_http_version` | `read_http_version` |
| `PARSE_INT_3` と、その前の長さの確認 | `read_status_code` |
| `parse_headers` | `read_headers` と `read_header` |
| `is_complete` | `check_head_is_complete` |
| `parse_request`、`parse_response` | `phr_parse_request`、`phr_parse_response` の中 |
| `token_char_map` | `token_chars` |
| `IS_PRINTABLE_ASCII` と制御文字の条件 | `is_control` |
| `CHECK_EOF`、`EXPECT_CHAR('\012')` | `at_end`、`read_newline` |
| `buf`、`buf_end` | `struct input` の `pos`、`end` |
| `_bufsz`、`bufsz`、`v`（復号） | `bufsz`、`len`、`digit` |
