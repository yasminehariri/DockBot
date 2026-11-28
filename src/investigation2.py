# Investigation 2 DFA (minimal 8-state DFA from Section 2.2)

from dfa_simulator import DFA


# Set of states
Q = {"A", "B", "C", "D", "E", "F", "G", "H"}

# Input alphabet
sigma = {"p", "d", "c"}

# Transition function
delta = {
    "A": {"p": "A", "d": "A", "c": "B"},
    "B": {"p": "C", "d": "C", "c": "D"},
    "C": {"p": "E", "d": "E", "c": "F"},
    "D": {"p": "G", "d": "G", "c": "H"},
    "E": {"p": "A", "d": "A", "c": "B"},
    "F": {"p": "C", "d": "C", "c": "D"},
    "G": {"p": "E", "d": "E", "c": "F"},
    "H": {"p": "G", "d": "G", "c": "H"}
}

# Initial state
q0 = "A"

# Accepting states
F = {"E", "F", "G", "H"}

# Construct the DFA
history_dfa = DFA(Q, sigma, delta, q0, F)
