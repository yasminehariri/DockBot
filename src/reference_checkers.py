def inventory_checker(w):

    # check the alphabet
    if any(symbol not in {"p", "d", "c"} for symbol in w):
        return False

    # start with zero items held
    inventory = 0

    # update the inventory after each symbol (one pass over the input)
    for symbol in w:

        if symbol == "p":
            inventory += 1      # pick up one item
        elif symbol == "d":
            inventory -= 1      # drop one item
        # "c" (scan) does not change the inventory

        # the inventory of the current prefix must stay between 0 and 3
        if inventory < 0 or inventory > 3:
            return False

    # check final inventory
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
