"""Ask a generator by hand, three times, and see how far it gets each time."""


def two_bags():
    print("    I take down the first one")
    yield "bag 1"
    print("    I go on from where I was")
    yield "bag 2"
    print("    the lorry is empty")


bags = two_bags()
print("I have called two_bags()")
print("next:", next(bags))
print("next:", next(bags))
print("next:", next(bags, "nothing more"))
