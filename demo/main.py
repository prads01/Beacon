from math_utils import (
    is_prime_naive, fib_recursive, bubble_sort, sum_unique, lcm_via_increment
)
from string_utils import (
    to_snake_case, remove_duplicate_chars, remove_duplicates_preserve_order,
    count_words, reverse_words
)
from data_processor import (
    load_and_filter, group_by_city, get_top_n_by_score,
    normalize_scores, merge_records
)


def demo():
    print("== Math ==")
    print("is_prime_naive(97):", is_prime_naive(97))
    print("fib_recursive(10):", fib_recursive(10))
    print("bubble_sort:", bubble_sort([5, 3, 2, 4, 1]))
    print("sum_unique:", sum_unique([1, 2, 2, 3, 1, 4]))
    print("lcm_via_increment:", lcm_via_increment(12, 18))

    print("\n== Strings ==")
    print("to_snake_case:", to_snake_case("HelloWorld  Example-Text"))
    print("remove_duplicate_chars:", remove_duplicate_chars("bananas"))
    print("remove_duplicates_preserve_order:", remove_duplicates_preserve_order(["a", "b", "a", "c", "b", "d"]))
    print("count_words:", count_words("The cat and the hat and cat"))
    print("reverse_words:", reverse_words("one two three four"))

    print("\n== Data ==")
    records = [
        {"id": 1, "name": "Ana", "age": "30", "city": "SF", "score": 10},
        {"id": 2, "name": "Bo", "age": "25", "city": "NY", "score": 12},
        {"id": 1, "name": "Ana", "age": "30", "city": "SF", "score": 13},
        {"id": 3, "name": "Cy", "age": "19", "city": "NY", "score": 7},
    ]
    filtered = load_and_filter(records, 21)
    print("filtered:", filtered)
    print("group_by_city:", group_by_city(filtered))
    print("top2:", get_top_n_by_score(filtered, 2))
    print("normalized:", normalize_scores(filtered))
    more = [{"id": 2, "city": "LA", "score": 15}]
    print("merged:", merge_records(filtered, more))


if __name__ == "__main__":
    demo()

