# The rules of the program

`pilot_main` serves one session. It reads its input with `host_get(index)` and answers with `host_out(code, a, b)`.
Input: index 0 is the number of messages, 1 the limit and 2 the epoch of the first route; message i is at 3+3i, 4+3i, 5+3i (op, a, b). Any value of 64 bits can come from any index.

It keeps four records: two routes, one session and one audit record, each in its own allocation, in that order. A **route** has `limit`, `used`, `epoch`, `ready`. The **session** has `sent` (the total sent) and `turns` (how often the roles changed). The **audit record** has `refused` (how many messages were refused) and `last` (the code of the last refusal).

1. If the first limit is 0 or more than 5000000: report (2, 0, 0) and return.
2. If allocation number k fails (k from 1): give back what was obtained, report (9, k, 0) and return.
3. At first the first route is active, with the given limit and epoch, used 0 and ready; the second is on standby and not ready; all else is 0.
4. Messages are served in order, at most 96 of them; the rest is ignored. Each gives exactly one report (code, epoch of the active route, used of the active route), taken after the message, with the route that was active before it.

| op | meaning | refused with (the first that applies) | if accepted (code 0) |
| --- | --- | --- | --- |
| 1 PREPARE(a=limit, b=epoch) | set up the standby route | 2: the limit is 0 or more than 5000000; 3: the epoch is not greater than that of the active route | standby becomes (a, 0, b, ready) |
| 2 SEND(a) | send on the active route | 4: a is more than limit - used of the active route; 5: the total sent would pass 1000000000 | used and sent grow by a |
| 3 PROMOTE | change the roles | 7: standby is not ready, or there were 96 changes | the active route is no longer ready; turns grows by 1; then the two routes change roles |
| 4 RETURN(a) | give back room | 6: a is more than used of the active route | used shrinks by a |

Any other op is refused with 1.

After a refused message, `refused` has grown by 1 and `last` is its code. An accepted message leaves the audit record alone.

5. At the end: report (100, epoch, used) of the active route, then (101, refused, last) of the audit record. Everything is given back.

# The properties

For every input and every outcome of the allocations:

- **P1** no access outside a live object.
- **P2** no arithmetic of the program wraps or loses bits.
- **P3** every allocation that was obtained is given back exactly once.
- **P4** `pilot_main` always returns; it never aborts.
- **P5** a refused message changes nothing but the audit record; an accepted one changes only what the rules name, and to the values that they name.
- **P6** the reports are those of the rules, in number, order and content; the audit record follows the rules.
- **P7** after every message: the active route is ready; used <= limit <= 5000000 for both routes; if the standby route is ready, its epoch is greater than that of the active route; sent <= 1000000000; turns is at most the number of messages so far.
