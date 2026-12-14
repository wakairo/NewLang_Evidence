# Supplemental investigation of the Trial 20 ASan Heavy timeout

PR #2241 head b4c30fe0b5ef8917b66b09c1f8deb09b82622759,
tree 136b80972054b0daed80c029bc872bff40464d11.

Independent of the required GitHub Actions job, C built the existing targeted
Debug GCC 14.2.0 ASan frontend and test executable with CMake 3.31.8.
The initial shard invocation refused the incomplete inventory before any test
ran. The existing Heavy CMake overlay then refused the frontend-only
configuration, also before any test ran. Both original stops are included.
C used the existing serial CTest registration to run the two affected tests.
The underlying CTest exit status and both verified JUnit cases were success.
This supplemental observation uses no LLVM and one worker.
The required full Clang ASan result is tracked on #2241.
