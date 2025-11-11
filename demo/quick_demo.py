"""
Quick Demo Functions - Designed for fast refactoring demos
Each function has obvious improvements that can be shown quickly
"""


# Demo 1: Bad variable names and nested loops
def process_data(d, x):
    r = []
    for i in d:
        for j in x:
            if i == j:
                r.append(i)
    return r


# Demo 2: Repeated code and no error handling
def calculate_score(data):
    total = 0
    count = 0
    for item in data:
        total = total + item['score']
        count = count + 1
    avg = total / count

    total2 = 0
    count2 = 0
    for item in data:
        total2 = total2 + item['age']
        count2 = count2 + 1
    avg2 = total2 / count2

    return avg, avg2


# Demo 3: Inefficient string concatenation
def build_report(items):
    result = ""
    for item in items:
        result = result + "Name: " + item['name'] + "\n"
        result = result + "Score: " + str(item['score']) + "\n"
        result = result + "---\n"
    return result


# Demo 4: Nested conditionals
def get_discount(user, amount):
    if user:
        if user.get('premium'):
            if amount > 100:
                return 0.2
            else:
                return 0.1
        else:
            if amount > 100:
                return 0.05
            else:
                return 0
    else:
        return 0


# Demo 5: Manual implementation of built-ins
def find_max_value(numbers):
    max_val = numbers[0]
    for i in range(1, len(numbers)):
        if numbers[i] > max_val:
            max_val = numbers[i]
    return max_val


# Demo 6: No list comprehension
def filter_active_users(users):
    result = []
    for user in users:
        if user.get('active') == True:
            result.append(user)
    return result
