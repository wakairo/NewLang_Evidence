"""Without dec_out the count only drifts up. With a W-bit count it wraps to 0 while a link exists."""
import sys
W = int(sys.argv[1]); count = 0
keeper = 1; count = (count + 1) % 2**W          # root.next = n, a real link
steps = 0
while count:                                    # add y; y.next = n; release y (y's own count is 0)
    count = (count + 1) % 2**W; steps += 1
print(f'{W}-bit count: after {steps} rounds of add/link/release the count is 0 and 1 real link remains')
