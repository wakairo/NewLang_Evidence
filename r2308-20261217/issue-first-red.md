## FIRST RED — fixed-main ordinary CHECK, first meaningful prediction difference

Target only: protected main `affe22b01503b7b839115e7e75caf8e99783ff94`, tree `b284c574de1bd59f342551b5867f8b91126eb3ac`. LLVM-disabled Release build of `newlangc` SHA-256 `f4d47f17c58cb5f0639f8fdf53211d3219c3edcb135aad015fd44aa92db28589`. The five frozen sources were checked in filename order; no candidate was fetched.

First difference: `r01_read_forward.nl` (original 148 bytes, SHA-256 `1b8917242927ac1cce6280e526395e781af9c17f54e82a927ade843ed8c0d486`) was predicted ACCEPT with observed value `usize(7)`, but `newlangc --check` exited 3. stdout 0 bytes (SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`); stderr 166 bytes (SHA-256 `3640af08e5d059d5c87e2b42757b667535da9185a1b6b1151186863c637f95f5`), verbatim:

```text
/workspace/r2308_independent_97amnp_3/r01_read_forward.nl:3:30-3:31: error(unsupported)[LOCAL-LOAN-PROFILE]: requires a supported current lexical root or fixed field
```

UTC 2026-12-17T07:52:34.224319–07:52:34.225767. Earliest stop is direct lexical-local loan eligibility before read/result-forwarding. This is a compiler profile refusal for the spec-admissible direct `usize` local, not evidence of the predicted `read` behavior. Original and raw files remain unchanged in `/workspace/r2308_independent_97amnp_3/raw-check`. The other two positive sources also stop at `LOCAL-LOAN-PROFILE`; both negative sources reject there before their intended mode/scope conditions, so their oracle-specific rejection has not been observed. Full raw table follows in FINAL.\n