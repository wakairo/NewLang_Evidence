# C review of the cycle 6 integration (#2460, HEAD 74f221464d2bf2ac83588506af169ae34eed806e, tree 7d3f39d8970a08652cfaa45fd0bf15bdd42064d3)
GCC 14.2.0, NEWLANG_FRONTEND_ONLY=ON.
- ../cycle6-baseline-edda6c4/gen.py: 26 of 26 positives native (0 on main). Negatives reach their check, except `double-free`, whose input is wrong (duplicate binding).
- b2456/fuzz56.py (Evidence a928db39), 4,000 seeds from 70000, on #2458 alone (f96893d2): 1,159 unsafe programs, none accepted; 134 of them stop at the intended check
  (ALLOCATED-DOMAIN-MISMATCH 69, P3-STALE-POINTER 65), the rest at a precision diagnostic. 670 of 2,638 safe programs accepted (joins of links are stage C).
- x.py COMPILER N SEED: random swaps of nodes, links and payloads, destroy or take and reinitialize, follow. 300 from 1 and 900 from 1000 with the compiler built with
  AddressSanitizer: 1,162 safe programs native with the expected values (half with ASan/UBSan), 38 unsafe all P3-STALE-POINTER.
- sw.py OLD NEW over 2,389 tracked .nl files, compiler built with ASan: none lost, 11 newly accepted, no crash.
- cycle 5 af.py 5000 5250: 154 native over 9,688 paths, 63 illegal all rejected, no intact seed rejected.
- #2417 sources (Evidence 288391f2): every inline and helper form of t2 in all versions is native; its negatives stop at P3-STALE-POINTER or P3-GOVERNED-ROOTS-LIVE.
  insque/remque as functions stop at P8-SIGNATURE-PRECISION. t1_k2 (a wrong program that the contract says Pank does not detect) aborts as on main.
