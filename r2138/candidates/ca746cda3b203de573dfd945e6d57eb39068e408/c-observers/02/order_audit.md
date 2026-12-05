Case 02 original C. nl_fn_11 passes through its formal; nl_fn_12 uses the
same formal in successive calls at lines 17–22, and reads the first
result for a discarded call at 25–27 before returning the second
retained result at 28. The entry also reuses the original at lines
35–39. The observer calls the emitted functions on fresh Copy values.
