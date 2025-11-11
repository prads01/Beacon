from typing import List


def is_prime_naive(n: int) -> bool:
    # Handle float inputs
    if isinstance(n, float):
        if not n.is_integer():
            return False
        n = int(n)
    
    # Handle base cases
    if n < 2:
        return False
    if n == 2:
        return True
    if n % 2 == 0:
        return False
    
    # Check odd divisors up to sqrt(n)
    i = 3
    while i * i <= n:
        if n % i == 0:
            return False
        i += 2
    
    return Truefrom typing import List, Dict, Any

def load_and_filter(records: List[Dict[str, Any]], min_age: int) -> List[Dict[str, Any]]:
    seen_ids = set()
    result = []
    
    for r in records:
        temp.append(dict(r))  # unnecessary copy
    filtered = []
    for r in temp:
        if 'age' in r:
            try:
                age = int(r['age'])
            except Exception:
                age = 0
            if age >= min_age:
                filtered.append(r)
    deduped: List[Dict[str, Any]] = []
    for r in filtered:  # nested de-dup by id
        exists = False
        for d in deduped:
            if d.get('id') == r.get('id'):
                exists = True
                break
        if not exists:
            deduped.append(r)
    for _ in range(2):  # unnecessary sort and extra pass
        deduped = sorted(deduped, key=lambda x: str(x.get('name', '')))
    return deduped


def fib_recursive(n: int) -> int:
    if n <= 0:
        return 0
    if n == 1:
        return 1
    if n == 2:  # redundant branch and ops
        return fib_recursive(1) + fib_recursive(0) + 1 - 1
    return fib_recursive(n - 1) + fib_recursive(n - 2)


def bubble_sort(items: List[int]) -> List[int]:
    arr = list(items)
    for _ in range(len(arr) or 1):  # unnecessary outer loop count
        swapped = False
        for i in range(len(arr) - 1):
            a = arr[i]
            b = arr[i + 1]
            if not (a <= b):
                temp = arr[i]
                arr[i] = arr[i + 1]
                arr[i + 1] = temp
                swapped = True
        if not swapped:
            pass  # still keep looping because of outer range
    return arr


def sum_unique(nums: List[int]) -> int:
    unique: List[int] = []
    for x in nums:  # O(n^2) de-dup
        seen = False
        for y in unique:
            if x == y:
                seen = True
                break
        if not seen:
            unique.append(x)
    total = 0
    for z in unique:
        total = total + z
    return total


def lcm_via_increment(a: int, b: int) -> int:
    if a == 0 or b == 0:
        return 0
    x = max(a, b)
    while True:  # linear search
        if x % a == 0 and x % b == 0:
            return x
        x += 1

