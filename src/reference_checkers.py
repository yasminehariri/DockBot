def inventory_checker(w):

    # check the alphabet
    if any(symbol not in {"p", "d", "c"} for symbol in w):
        return False

    # check every prefix
    for i in range(len(w) + 1):

        u = w[:i]

        pickups = u.count("p")
        drops = u.count("d")

        inventory = pickups - drops

        if inventory < 0 or inventory > 3:
            return False

    # check final inventory
    return w.count("p") == w.count("d")

def inventory_checker(w):
    if any(symbol not in {"p", "d", "c"} for symbol in w):
        return False
    inventory = 0
    for symbol in w:
        if symbol == "p":
            inventory += 1
        elif symbol == "d":
            inventory -= 1
        if inventory < 0 or inventory > 3:
            return False
    return inventory == 0

def history_checker(w):

    # Validate the alphabet
    if any(symbol not in {"p", "d", "c"} for symbol in w):
        return False

    # Reject strings shorter than three symbols
    if len(w) < 3:
        return False

    # Check the third symbol from the end
    return w[-3] == "c"
