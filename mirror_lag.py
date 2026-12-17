"""Lagged transition counts in a finite word zipped with its reversal."""

from typing import NamedTuple


class Match(NamedTuple):
    """Occurrence count and inclusive endpoints of the matching start indices."""

    count: int
    first: int
    last: int


class MirrorIndex:
    """Build an exact noncyclic index from an iterable of hashable symbols."""

    def __init__(self, word):
        word = tuple(word)
        self._n = len(word)
        lanes = {}
        size = (self._n + 7) // 8
        for i, symbol in enumerate(zip(word, reversed(word))):
            if symbol not in lanes:
                lanes[symbol] = bytearray(size)
            lanes[symbol][i // 8] |= 1 << (i % 8)
        self._masks = {key: int.from_bytes(buf, "little") for key, buf in lanes.items()}

    def __len__(self):
        return self._n

    def transitions(self, lag):
        """Return {(left, right): Match(...)}; omit all transitions with no hits.

        The symbols are pairs. A hit at i means left occurs at i and right
        occurs at i + lag in the paired word. Positions are zero-based.
        """
        if isinstance(lag, bool) or not isinstance(lag, int):
            raise TypeError("lag must be an integer")
        if lag < 0:
            raise ValueError("lag must be nonnegative")
        stop = self._n - lag
        if stop <= 0:
            return {}
        result = {}
        seen = set()
        for right, high in self._masks.items():
            shifted = high >> lag
            for left, low in self._masks.items():
                pair = left, right
                if pair in seen:
                    continue
                mirror = right[::-1], left[::-1]
                seen.add(mirror)
                mask = low & shifted
                if not mask:
                    continue
                first = (mask & -mask).bit_length() - 1
                last = mask.bit_length() - 1
                count = mask.bit_count()
                result[pair] = Match(count, first, last)
                if pair != mirror:
                    result[mirror] = Match(count, stop - 1 - last, stop - 1 - first)
        return result
