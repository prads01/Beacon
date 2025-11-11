Refactor Demo (Python)

This mini project contains intentionally inefficient, overly complex, and redundant logic you can use to demo refactoring tools. Each file has multiple functions that are correct but suboptimal in readability, performance, or structure.

What’s inside
- `demo/math_utils.py` — naive prime, bubble sort, recursive Fibonacci, redundant loops.
- `demo/string_utils.py` — recompiled regexes, repeated passes, O(n^2) de-dupe, concat in loops.
- `demo/data_processor.py` — multi-pass filters, nested de-dup, unnecessary sorts/copies, naive merges.
- `demo/main.py` — small harness to exercise functions.

Run
- Python 3.8+
- `cd demo`
- `python main.py`

Refactor ideas
- Use sqrt bound for primes; memoize Fibonacci.
- Replace bubble sort with built-in `sorted` or remove redundant passes.
- Hoist regexes; avoid repeated lower/split/joins; use dict/set for membership.
- Combine passes over data; dedupe with a set of ids; avoid unnecessary copies/sorts.

Note: Code is intentionally written in a messy way to create opportunities for refactoring. It’s not meant to be a style reference.

