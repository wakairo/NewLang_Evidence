# Change alpha: a faster `find` (inside one function only)

Replace the body of `find` with one that moves a tag it has found to the front of its chain, so that a tag that is used often is found sooner. Tags that were taken away are still unlinked on the way.

Nothing outside `find` may change: not its name, its parameters, its result, nor any other function. What a caller can rely on stays the same:

- it returns the tag with exactly these bytes that is on the shelf now, or says that there is none;
- it may change the links (`heads` and `next`), and nothing else: not `at`, `size`, `times`, nor the number or the order of the tags in the table;
- afterwards every tag on the shelf can still be found.

The program must give the same output as before for every input.
