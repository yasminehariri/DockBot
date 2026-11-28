# formal DFA M = (Q, Sigma, delta, q0, F)
# acceptance is decided only by following the transition table
class DFA:

    def __init__(self, Q, sigma, delta, q0, F):
        self.Q = Q
        self.sigma = sigma
        self.delta = delta
        self.q0 = q0
        self.F = F

        # make sure the five components form a valid, complete DFA
        self.validate()

    def validate(self):

        # the initial state must belong to Q
        if self.q0 not in self.Q:
            raise ValueError(f"Initial state {self.q0} is not in Q")

        # accepting states must be a subset of Q
        if not self.F <= self.Q:
            raise ValueError(f"F contains states outside Q: {self.F - self.Q}")

        # delta must be complete: exactly one transition for every state and symbol
        for state in self.Q:

            if state not in self.delta:
                raise ValueError(f"No transitions defined for state {state}")

            for symbol in self.sigma:

                if symbol not in self.delta[state]:
                    raise ValueError(f"Missing transition delta({state}, {symbol})")

                if self.delta[state][symbol] not in self.Q:
                    raise ValueError(
                        f"delta({state}, {symbol}) = "
                        f"{self.delta[state][symbol]} is not in Q"
                    )

    def run(self, w):

        current_state = self.q0
        trace = [current_state]

        for symbol in w:

            # a symbol outside the alphabet rejects the input
            if symbol not in self.sigma:
                return False, trace

            current_state = self.delta[current_state][symbol]

            trace.append(current_state)

        accepted = current_state in self.F

        return accepted, trace

    @staticmethod
    def format_trace(w, trace):

        # display the computation as q0 -p-> q1 -c-> q1 ...
        text = trace[0]

        for symbol, state in zip(w, trace[1:]):
            text += f" -{symbol}-> {state}"

        return text
