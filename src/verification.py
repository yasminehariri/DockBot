
from itertools import product
from pathlib import Path
import csv

from investigation1 import inventory_dfa
from investigation2 import history_dfa

from reference_checkers import (
    inventory_checker,
    history_checker
)


ALPHABET = ("p", "d", "c")
MAX_LENGTH = 10


def generate_strings(max_length):

    for length in range(max_length + 1):

        for symbols in product(ALPHABET, repeat=length):

            yield "".join(symbols)


def verify_dfa(name, dfa, checker):

    total = 0
    agreements = 0
    disagreements = 0

    accepted = 0
    rejected = 0

    errors = []

    # accepted strings counted separately for each length
    accepted_by_length = [0] * (MAX_LENGTH + 1)

    for w in generate_strings(MAX_LENGTH):

        dfa_result, trace = dfa.run(w)
        checker_result = checker(w)

        total += 1

        if dfa_result:
            accepted += 1
            accepted_by_length[len(w)] += 1
        else:
            rejected += 1

        if dfa_result == checker_result:

            agreements += 1

        else:

            disagreements += 1

            errors.append({
                "investigation": name,
                "input": w,
                "dfa_result": dfa_result,
                "checker_result": checker_result,
                "trace": " -> ".join(trace)
            })

    return {
        "investigation": name,
        "total": total,
        "agreements": agreements,
        "disagreements": disagreements,
        "accepted": accepted,
        "rejected": rejected,
        "accepted_by_length": accepted_by_length,
        "errors": errors
    }


def display_results(result):

    print("\n" + "=" * 60)

    print(result["investigation"])

    print("=" * 60)

    print("Inputs tested:", result["total"])
    print("Agreements:", result["agreements"])
    print("Disagreements:", result["disagreements"])
    print("Accepted strings:", result["accepted"])
    print("Rejected strings:", result["rejected"])

    # accepted strings for each input length
    print("\nLength | Inputs | Accepted by DFA")
    for length, count in enumerate(result["accepted_by_length"]):
        print(f"{length:>6} | {3 ** length:>6} | {count:>6}")

    if result["disagreements"] == 0:
        print("\nVerification: PASS")
    else:
        print("Verification: FAIL")

        for error in result["errors"]:
            print("\nDisagreement:", error)


def save_results(results):

    project_root = Path(__file__).resolve().parent.parent

    results_folder = project_root / "results"

    results_folder.mkdir(exist_ok=True)

    summary_file = results_folder / "verification_results.csv"

    with open(summary_file, "w", newline="", encoding="utf-8") as file:

        writer = csv.writer(file)

        writer.writerow([
            "Investigation",
            "Inputs Tested",
            "Agreements",
            "Disagreements",
            "Accepted",
            "Rejected"
        ])

        for result in results:

            writer.writerow([
                result["investigation"],
                result["total"],
                result["agreements"],
                result["disagreements"],
                result["accepted"],
                result["rejected"]
            ])

    errors_file = results_folder / "disagreements.csv"

    with open(errors_file, "w", newline="", encoding="utf-8") as file:

        writer = csv.DictWriter(
            file,
            fieldnames=[
                "investigation",
                "input",
                "dfa_result",
                "checker_result",
                "trace"
            ]
        )

        writer.writeheader()

        for result in results:

            writer.writerows(result["errors"])

    print("\nResults saved to:")
    print(summary_file)
    print(errors_file)


def check_counting_formula(result):

    # Investigation 2 has a closed-form count, giving a third independent check:
    # a string of length n >= 3 is accepted iff its third symbol from the end
    # is c, and the other n - 1 positions are free, so 3^(n-1) strings are accepted.
    expected = [3 ** (n - 1) if n >= 3 else 0 for n in range(MAX_LENGTH + 1)]
    expected_total = sum(expected)

    print("\n" + "=" * 60)
    print("Investigation 2 - counting formula check")
    print("=" * 60)
    print("Expected accepted strings (sum of 3^(n-1), n = 3..10):", expected_total)
    print("Accepted by the DFA:", result["accepted"])

    if expected == result["accepted_by_length"]:
        print("Formula check: PASS (matches for every length)")
    else:
        print("Formula check: FAIL")


def run_verification():

    print("DOCKBOT - EXHAUSTIVE VERIFICATION")

    print("Alphabet:", ALPHABET)
    print("Input lengths: 0 through", MAX_LENGTH)

    result1 = verify_dfa(
        "Investigation 1",
        inventory_dfa,
        inventory_checker
    )

    result2 = verify_dfa(
        "Investigation 2",
        history_dfa,
        history_checker
    )

    display_results(result1)
    display_results(result2)

    check_counting_formula(result2)

    save_results([result1, result2])


if __name__ == "__main__":

    run_verification()
