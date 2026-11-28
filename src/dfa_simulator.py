class DFA:

    def __init__(self, Q, sigma, delta, q0, F):
        self.Q = Q
        self.sigma = sigma
        self.delta = delta
        self.q0 = q0
        self.F = F

    def run(self, w):

        current_state = self.q0
        trace = [current_state]

        for symbol in w:

            if symbol not in self.sigma:
                return False, trace

            current_state = self.delta[current_state][symbol]

            trace.append(current_state)

        accepted = current_state in self.F

        return accepted, trace