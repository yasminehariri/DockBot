# DockBot Computational Feasibility Audit - Verification Program

COSC 421 Theory of Computation, Fall 2026
Team: Yasmine El Hariri, Rama Mohamad

## Requirements

- Python 3 (no external libraries or services needed)

## Project structure

| File | Purpose | Project section |
|---|---|---|
| `src/dfa_simulator.py` | Formal DFA simulator (Q, Σ, δ, q0, F); checks that δ is complete, returns acceptance and the sequence of visited states | 6.1 |
| `src/investigation1.py` | Transition table of the Investigation 1 DFA (inventory validation, k = 3) | 6.1 |
| `src/investigation2.py` | Transition table of the Investigation 2 DFA (third symbol from the end is c) | 6.1 |
| `src/reference_checkers.py` | Independent direct checkers for both requirements (do not use the DFA tables) | 6.2 |
| `src/verification.py` | Exhaustive verification over all strings of length 0 to 10, per-length counts, and a counting-formula check for Investigation 2 | 6.3 |
| `src/rejected_alternative.py` | Tests the incorrect assumption "equal numbers of p and d is enough" and finds counterexamples | 6.5 |
| `src/main.py` | Menu: example tests with state traces, custom inputs, exhaustive verification, individual examples, rejected alternative | 6.1 to 6.5 |
| `src/app.py` | Optional visual interface (Streamlit) built on the same DFAs and checkers | 6.1 to 6.5 |
| `results/verification_results.csv` | Summary of the exhaustive verification | 6.3 |
| `results/disagreements.csv` | Every input where the DFA and checker disagree (empty if none) | 6.3 |

## How to run

Open a terminal in the `src` folder, then:

**Interactive menu:**

```
python main.py
```

| Option | What it does |
|---|---|
| 1, 2 | Run the example test cases for Investigation 1 or 2, showing state traces |
| 3, 4 | Enter your own input for Investigation 1 or 2 |
| 5 | Run the exhaustive verification |
| 6 | Show each member's individual verification example (Section 6.4) |
| 7 | Run the rejected-alternative analysis (Section 6.5) |
| 8 | Exit |

**Exhaustive verification only:**

```
python verification.py
```

**Rejected-alternative analysis only:**

```
python rejected_alternative.py
```

On some systems, use `python3` instead of `python`.

**Additional visual interface:**

The command-line program above needs nothing but Python. The visual interface additionally needs Streamlit, installed once:

```
python -m pip install streamlit
```

Then, from the `src` folder:

```
python -m streamlit run app.py
```

A browser tab opens with five tabs: Investigation 1 and 2 (enter an input, see the live DFA diagram with the path highlighted, and step through the computation), exhaustive verification, individual examples, and the rejected alternative.

## Expected results

| Investigation | Inputs tested | Agreements | Disagreements |
|---|---|---|---|
| Investigation 1 | 88573 | 88573 | 0 |
| Investigation 2 | 88573 | 88573 | 0 |

88573 = 3^0 + 3^1 + ... + 3^10 strings over {p, d, c} of length 0 to 10.

The Investigation 2 DFA accepts 29520 strings, which equals 3^2 + 3^3 + ... + 3^9, as predicted by the counting formula (3^(n-1) accepted strings of each length n >= 3).

The rejected alternative ("equal numbers of p and d is enough") gives the wrong answer on 10316 of the 88573 strings; the shortest counterexample is dp.

Finite testing supports, but does not prove, correctness for inputs of every length. General correctness is established by the proofs in the report.