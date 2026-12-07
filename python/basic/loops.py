# Python has a powerful for loop which is used for iteration over a list, dictionary or even a regular for loop for n times.
# Python uses a for ... in... syntax the most

users = {"Hans": "active", "Éléonore": "inactive", "景太郎": "active"}

for user, status in users.copy().items():
    if status == "inactive":
        del users[user]


active_users = {}

only_keys = list(users.keys())
print(f"\nOnly Keys: {only_keys}\n")

for user, status in users.items():
    if status == "active":
        active_users[user] = status

print(active_users)

print("\nRange function")
# Here the loop begins from 5, but excludes 10.
# The range function is versatile. It has 3 versions:
# With a single argument it begins from 0 and ends one number before the specified argument
# With 2 args, it begins at the first arg and ends at one number before the second argument
# The third arg is special. It defines the step of iteration. By default the step is 1. We can specify different step as needed.
print("================ From 0 ================")
for r in range(5):
    print(r)

print("================ From 5 ================")
for r in range(5, 10):
    print(r)

print("================ From 15 with steps of 5 ================")
for r in range(15, 50, 5):
    print(r)


# Python has this strange feature in which we can attach an `else` clause to the loop
# That is especially useful when there's a `break` inside the loop.
# The `else` clause will only be executed after the loop is complete and has not been broken out of by the `break` keyword
# The else clause is skipped only when the loop is broken. Otherwise when the loop is successfuly executed with regular things or even when it contains `continue`, it won't be affected.
for i in range(5):
    if i == 3:
        break

    print(i)
else:
    print("Loop completed!")
