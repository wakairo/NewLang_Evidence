
### main
runs: {'right': 24}
FALSE ACCEPTANCES: []

- right Allocation: P13-JOIN-PRECISION 9
- right HeapArray: accepted 9, SPAN-ELEMENT-BOUNDS 1
- right LifetimeDomain: P13-JOIN-PRECISION 9
- right Storage: P13-JOIN-PRECISION 7, P8-SIGNATURE-PRECISION 1
- right grant: accepted 6, CONTROL-PATH-LIMIT 2
- right slot: P13-JOIN-PRECISION 7, P2-SYNTAX-UNSUPPORTED 1
- right struct: P13-JOIN-PRECISION 8
- right struct with HeapArray: accepted 8
- right two backings: accepted 1
- wrong different ones: P6-AVAILABILITY-JOIN 1
- wrong not released: P13-JOIN-PRECISION 38, P5-SCOPE-OBLIGATION 22, CONTROL-PATH-LIMIT 2, P8-SIGNATURE-PRECISION 1, P2-SYNTAX-UNSUPPORTED 1
- wrong old value used: P13-JOIN-PRECISION 2, INTEGER-ARITHMETIC-PRECISION 1
- wrong one arm gives nothing back: P5-SCOPE-OBLIGATION 52, P13-JOIN-PRECISION 10, P8-SIGNATURE-PRECISION 1, P2-SYNTAX-UNSUPPORTED 1
- wrong released in one arm too: P3-USE-AFTER-CONSUME 57, P13-JOIN-PRECISION 5, P8-SIGNATURE-PRECISION 1, P2-SYNTAX-UNSUPPORTED 1
- wrong released two times: P13-JOIN-PRECISION 38, P3-USE-AFTER-CONSUME 22, CONTROL-PATH-LIMIT 2, P8-SIGNATURE-PRECISION 1, P2-SYNTAX-UNSUPPORTED 1
- wrong the old name is released too: P13-JOIN-PRECISION 38, P3-USE-AFTER-CONSUME 22, CONTROL-PATH-LIMIT 2, P8-SIGNATURE-PRECISION 1, P2-SYNTAX-UNSUPPORTED 1

### ed44547f
runs: {'right': 64}
FALSE ACCEPTANCES: []

- right Allocation: accepted 8, P6-JOIN-PRECISION 1
- right HeapArray: accepted 9, SPAN-ELEMENT-BOUNDS 1
- right LifetimeDomain: accepted 8, P6-JOIN-PRECISION 1
- right Storage: accepted 7, P8-SIGNATURE-PRECISION 1
- right grant: accepted 8
- right slot: accepted 7, P2-SYNTAX-UNSUPPORTED 1
- right struct: accepted 8
- right struct with HeapArray: accepted 8
- right two backings: accepted 1
- wrong different ones: P6-AVAILABILITY-JOIN 1
- wrong not released: P5-SCOPE-OBLIGATION 62, P8-SIGNATURE-PRECISION 1, P2-SYNTAX-UNSUPPORTED 1
- wrong old value used: P6-JOIN-PRECISION 2, INTEGER-ARITHMETIC-PRECISION 1
- wrong one arm gives nothing back: P5-SCOPE-OBLIGATION 62, P8-SIGNATURE-PRECISION 1, P2-SYNTAX-UNSUPPORTED 1
- wrong released in one arm too: P3-USE-AFTER-CONSUME 62, P8-SIGNATURE-PRECISION 1, P2-SYNTAX-UNSUPPORTED 1
- wrong released two times: P3-USE-AFTER-CONSUME 62, P8-SIGNATURE-PRECISION 1, P2-SYNTAX-UNSUPPORTED 1
- wrong the old name is released too: P3-USE-AFTER-CONSUME 62, P8-SIGNATURE-PRECISION 1, P2-SYNTAX-UNSUPPORTED 1
