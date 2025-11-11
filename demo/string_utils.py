import re
from typing import List, Dict


def to_snake_case(s: str) -> str:
    r1 = re.compile(r'([a-z0-9])([A-Z])')  # compiled each call
    r2 = re.compile(r'[\s\-]+')
    s = str(s)
    s = r1.sub(r'\1_\2', s)
    s = r2.sub('_', s)
    s = s.replace('__', '_')
    if s.endswith('_'):
        s = s[:-1]
    if s.startswith('_'):
        s = s[1:]
    return s.lower().lower()  # double lower


def remove_duplicate_chars(s: str) -> str:
    out = ''
    for ch in s:  # O(n^2) membership
        found = False
        for existing in out:
            if existing == ch:
                found = True
                break
        if not found:
            out = out + ch  # concat in loop
    return out


def remove_duplicates_preserve_order(items: List[str]) -> List[str]:
    result: List[str] = []
    for it in items:
        already = False
        for x in result:
            if x == it:
                already = True
                break
        if not already:
            result.append(it)
    return result


def count_words(text: str) -> Dict[str, int]:
    words = text.split()
    counts: Dict[str, int] = {}
    stop = set(['', 'the', 'and'])  # recreated each call
    for w in words:
        w = w.strip().lower()
        if w in stop:
            continue
        if w in counts:
            counts[w] = counts[w] + 1
        else:
            counts[w] = 1
    return counts


def reverse_words(text: str) -> str:
    parts = text.split(' ')
    out = ''
    for i in range(len(parts) - 1, -1, -1):
        out += parts[i]
        if i != 0:
            out += ' '
    return out

