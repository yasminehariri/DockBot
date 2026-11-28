# Investigation 1 DFA (inventory validation, k = 3, Section 1.2)

from dfa_simulator import DFA


# set of states
Q = {"q0", "q1", "q2", "q3", "qD"}

# input alphabet
sigma = {"p", "d", "c"}

# transition function delta
delta = {
    "q0": {"p": "q1", "d": "qD", "c": "q0"},
    "q1": {"p": "q2", "d": "q0", "c": "q1"},
    "q2": {"p": "q3", "d": "q1", "c": "q2"},
    "q3": {"p": "qD", "d": "q2", "c": "q3"},
    "qD": {"p": "qD", "d": "qD", "c": "qD"}
}

# initial state
q0 = "q0"

# set of final states which is subset of Q
F = {"q0"}


# construct the DFA
inventory_dfa = DFA(Q, sigma, delta, q0, F)