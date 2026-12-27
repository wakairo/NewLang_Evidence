# first_action

Decides the first command of a mail request.

The request's mailbox is *already open* when the request and the connection both name a mailbox, the two names are the same, and the two validity values do not differ. Validity values differ only when both are given and they are not the same. All strings are ordinary C strings; every pointer in the two structs may be NULL.

- An upload is always `DO_APPEND`.
- A custom command: `DO_LIST` if the mailbox is already open or the request names none, otherwise `DO_SELECT`.
- Otherwise, if the mailbox is already open: `DO_FETCH` when `uid` or `index` is given, else `DO_SEARCH` when `query` is given, else `DO_LIST`.
- Otherwise: `DO_SELECT` when the request names a mailbox and `uid`, `index` or `query` is given, else `DO_LIST`.

Today names and validity values are compared byte by byte.

## The change

Mail servers do not distinguish upper and lower case here. Compare both the mailbox names and the validity values without regard to the case of the ASCII letters A-Z. Other bytes, including bytes above 127, must match exactly, whatever the locale is.
