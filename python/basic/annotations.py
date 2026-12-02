from typing import Optional, Union


# We can use Union to indicate the possible data types of a variable
def square(x: Union[int, float, None]) -> float:
    if x is None:
        return 0
    return x**2


# Another way to declare possible data types of a variable is to use |
def cube(x: float | None) -> float:
    if x is None:
        return 0
    return x**3

# When we declare a variable as Optional, it doesn't mean that we can skip passing the variable.
# It simply means, it accepts None as the data type of the variable.
def quad(x: Optional[float | str]) -> float:
    if x is None:
        return 0
    if isinstance(x, str):
        return int(x) ** 4
    return x**4

test = None
print(quad(test))
test = "12"
print(quad(test))
test = {}
print(quad(test))
