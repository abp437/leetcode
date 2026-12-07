def variadic(positional, *args):
    """Demonstrates the usage of positional args and variadic positional args"""

    print(positional)
    for arg in args:
        print(arg)


variadic(10, 373, "46", 387)


def multiply(*args) -> int:
    """Multiples the list of args using variadic positional args"""

    product = 1
    for arg in args:
        product *= arg

    return product


def sum_nums(*args) -> int:
    """Sums the list of args using variadic positional args"""

    return sum(args)


def keyword_args(**kwargs):
    """Demonstrates the usage of Keyword Args"""

    for kw in kwargs:
        print(kw, ":", kwargs[kw])


print(sum_nums(10, 37, 46, 387))
print(multiply(10, 373, 46, 387))
print("===================")
keyword_args(boy="Poppy", girl="Jumbo")
