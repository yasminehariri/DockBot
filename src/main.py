
from investigation1 import inventory_dfa
from investigation2 import history_dfa
from verification import run_verification
from rejected_alternative import analyze_rejected_alternative
from reference_checkers import (
    inventory_checker,
    history_checker
)


def test_examples(title, dfa, checker, test_cases):

    passed = 0

    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)

    for w, expected in test_cases:

        dfa_result, trace = dfa.run(w)
        checker_result = checker(w)

        success = dfa_result == checker_result == expected

        if success:
            passed += 1

        print(f"\nInput: {w or 'ε'}")
        print("State trace:", dfa.format_trace(w, trace))
        print("Expected:", "ACCEPT" if expected else "REJECT")
        print("DFA:", "ACCEPT" if dfa_result else "REJECT")
        print("Checker:", "ACCEPT" if checker_result else "REJECT")
        print("Test:", "PASS" if success else "FAIL")

    print(f"\nTests passed: {passed}/{len(test_cases)}")


def test_investigation1():

    test_cases = [
        ("", True),
        ("ccc", True),
        ("pd", True),
        ("pppddd", True),
        ("ppcdd", True),
        ("ppppdddd", False),
        ("dp", False),
        ("ppd", False),
        ("pdp", False)
    ]

    test_examples(
        "INVESTIGATION 1 - INVENTORY VALIDATION",
        inventory_dfa,
        inventory_checker,
        test_cases
    )


def test_investigation2():

    test_cases = [
        ("", False),
        ("c", False),
        ("cc", False),
        ("cpp", True),
        ("ccc", True),
        ("pcdd", True),
        ("ppcdd", True),
        ("ppdc", False),
        ("ccpdd", False),
        ("pdc", False),
        ("cccp", True)
    ]

    test_examples(
        "INVESTIGATION 2 - HISTORY VALIDATION",
        history_dfa,
        history_checker,
        test_cases
    )


def interactive_test(dfa, checker):

    while True:

        w = input("\nEnter commands or 'back': ").strip()

        if w.lower() == "back":
            break

        if any(symbol not in {"p", "d", "c"} for symbol in w):
            print("Invalid alphabet.")
            continue

        result, trace = dfa.run(w)
        reference = checker(w)

        print("State trace:", dfa.format_trace(w, trace))
        print("Final state:", trace[-1])
        print("DFA:", "ACCEPT" if result else "REJECT")
        print("Checker:", "ACCEPT" if reference else "REJECT")
        print("Agreement:", "YES" if result == reference else "NO")



def individual_examples():

    # Section 6.4: one informative input chosen by each team member
    examples = [
        ("Rama Mohamad", "Investigation 1", inventory_dfa, "ppppdddd",
         "Exceeding the maximum inventory capacity"),
        ("Yasmine El Hariri", "Investigation 2", history_dfa, "cccp",
         "Several c's, but only the third symbol from the end decides"),
    ]

    print("\n" + "=" * 60)
    print("INDIVIDUAL VERIFICATION CONTRIBUTIONS")
    print("=" * 60)

    for name, investigation, dfa, w, prop in examples:

        result, trace = dfa.run(w)

        print(f"\nContributor: {name} ({investigation})")
        print("Input:", w)
        print("Property investigated:", prop)
        print("Visited states:", dfa.format_trace(w, trace))
        print("Final result:", "ACCEPT" if result else "REJECT")


def main():

    while True:

        print("\n" + "=" * 60)
        print("DOCKBOT - COMPUTATIONAL FEASIBILITY AUDIT")
        print("=" * 60)

        print("1. Test Investigation 1 examples")
        print("2. Test Investigation 2 examples")
        print("3. Custom Investigation 1 input")
        print("4. Custom Investigation 2 input")
        print("5. Run exhaustive verification")
        print("6. Individual verification examples")
        print("7. Rejected alternative analysis")
        print("8. Exit")

        choice = input("\nSelect an option: ")

        if choice == "1":
            test_investigation1()

        elif choice == "2":
            test_investigation2()

        elif choice == "3":
            interactive_test(
                inventory_dfa,
                inventory_checker
            )

        elif choice == "4":
            interactive_test(
                history_dfa,
                history_checker
            )

        elif choice == "5":
            run_verification()

        elif choice == "6":
            individual_examples()

        elif choice == "7":
            analyze_rejected_alternative()

        elif choice == "8":
            break

        else:
            print("Invalid option.")


if __name__ == "__main__":
    main()
