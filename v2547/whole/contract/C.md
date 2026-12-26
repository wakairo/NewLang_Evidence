# first_action

`first_action(want, want_validity, open, open_validity, upload, custom, uid_or_index, query) -> u8` decides the first command of a mail request. The result is 0 append, 1 list, 2 fetch, 3 search, 4 select.

`want` and `want_validity` are the mailbox and the validity value that the request names; `open` and `open_validity` are those of the connection. Each of the four may be `None`. The four flags say that the request is an upload, has a custom command, has a uid or an index, has a query.

The request's mailbox is *already open* when the request and the connection both name a mailbox, the two names are the same, and the two validity values do not differ. Validity values differ only when both are given and they are not the same.

- An upload is always append.
- A custom command: list if the mailbox is already open or the request names none, otherwise select.
- Otherwise, if the mailbox is already open: fetch when `uid_or_index` is set, else search when `query` is set, else list.
- Otherwise: select when the request names a mailbox and `uid_or_index` or `query` is set, else list.

Today names and validity values are compared byte by byte.

## The change

Mail servers do not distinguish upper and lower case here. Compare both the mailbox names and the validity values without regard to the case of the ASCII letters A-Z. Other bytes, including bytes above 127, must match exactly, whatever the locale is.
