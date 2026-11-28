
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

    for w in generate_strings(MAX_LENGTH):

        dfa_result, trace = dfa.run(w)
        checker_result = checker(w)

        total += 1

        if dfa_result:
            accepted += 1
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

    if result["disagreements"] == 0:
        print("Verification: PASS")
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

    save_results([result1, result2])


if __name__ == "__main__":

    run_verification()
