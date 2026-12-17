# mirror-lag-index

Count non-wrapping transitions in a sequence paired with its reversal.
Each entry of a word is paired with the entry at the same distance from
the other end. Query any nonnegative lag for exact counts and witnesses.

Python 3.10+, standard library only. Copy `mirror_lag.py` into your project.

## Example

    >>> from mirror_lag import MirrorIndex
    >>> idx = MirrorIndex("banana")
    >>> hits = idx.transitions(1)
    >>> hits[(("a", "n"), ("n", "a"))]
    Match(count=2, first=1, last=3)
    >>> sum(entry.count for entry in hits.values())
    5
    >>> idx.transitions(6)
    {}

The input may be any finite iterable of hashable symbols. An input of
length `n` gives a paired word `s[i] = (word[i], word[n-1-i])`. A lag
`d` hit on a key `(u, v)` means that `s[i] == u` and `s[i+d] == v`.
Indices are zero-based; `first` and `last` refer to start indices. Missing
keys have no occurrences. Lag zero reports self-transitions. Negative
lags, booleans and non-integers are rejected.

## Why reflection helps

Reversing each symbol swaps its two entries. Reversing a transition
also swaps its endpoints. Thus each match at index `i` gives a match of
the reflected key at `n-1-d-i`. One bit-mask intersection per orbit is
enough. Counts survive this transformation, but the first and last
indices exchange roles. Self-reflected keys must not be double counted.

For `s` distinct paired symbols and `n` positions, the index uses
`O(s * ceil(n/8))` mask bytes in addition to Python object overhead.
A query performs `O(s²)` dictionary operations and at most
`(s²+s)/2` intersections of integers up to `n` bits. Use a small
alphabet: a scan is preferable if almost every paired symbol is unique.

## Tests

    python -B -m unittest -q
    python -B -m doctest README.md

Includes every binary word through length eight, seeded randomized
inputs, machine-word boundaries, fixed orbits, and invalid calls.
MIT licensed.
