import random
import unittest
from itertools import combinations
from dfa import (DFA, backward_depth, coarse_partition, minimize, equivalent,
                 example_dfa, refinement_example, reachable_dfa, labeled_equivalent)


def reference_count(dfa):
    """Independent table-filling algorithm: count equivalence classes."""
    d = reachable_dfa(dfa)
    pairs = list(combinations(d.states, 2))
    bad = {frozenset((p, q)) for p, q in pairs if (p in d.finals) != (q in d.finals)}
    while True:
        size = len(bad)
        for p, q in pairs:
            if any(frozenset((d.transitions[p, a], d.transitions[q, a])) in bad for a in d.alphabet):
                bad.add(frozenset((p, q)))
        if len(bad) == size:
            break
    representatives = []
    for q in d.states:
        if all(frozenset((q, r)) in bad for r in representatives):
            representatives.append(q)
    return len(representatives)


class TestMinimization(unittest.TestCase):
    def check_dfa(self, d, expected=None):
        m, trace = minimize(d)
        self.assertTrue(equivalent(d, m))
        self.assertEqual(len(m.states), reference_count(d))
        if expected is not None:
            self.assertEqual(len(m.states), expected)
        return trace

    def test_merge(self):
        self.check_dfa(example_dfa(), 2)

    def test_depth(self):
        self.assertEqual(backward_depth(example_dfa()), {'q0': 1, 'q1': 0, 'q2': 0})

    def test_refinement(self):
        trace = self.check_dfa(refinement_example(), 5)
        self.assertGreater(trace['rounds'], 0)

    def test_no_accepting_states(self):
        d = example_dfa()
        self.check_dfa(DFA(d.states, d.alphabet, d.transitions, d.start, frozenset()), 1)

    def test_all_accepting_states(self):
        d = example_dfa()
        self.check_dfa(DFA(d.states, d.alphabet, d.transitions, d.start, frozenset(d.states)), 1)

    def test_unreachable(self):
        d = example_dfa()
        tr = dict(d.transitions)
        tr.update({('u', a): 'u' for a in d.alphabet})
        self.check_dfa(DFA(d.states + ('u',), d.alphabet, tr, d.start, d.finals | {'u'}), 2)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            DFA(('q',), ('0',), {}, 'q', frozenset())

    def test_non_equivalence(self):
        d = example_dfa()
        other = DFA(d.states, d.alphabet, d.transitions, d.start, frozenset())
        self.assertFalse(equivalent(d, other))

    def test_finite_language(self):
        d = DFA(('s', 'f', 'dead'), ('a',), {('s', 'a'): 'f', ('f', 'a'): 'dead', ('dead', 'a'): 'dead'}, 's', frozenset({'f'}))
        self.check_dfa(d, 3)

    def test_distinguishable_finals(self):
        d = example_dfa()
        m, trace = minimize(d, distinguishable_finals=True)
        self.assertEqual(len(m.states), 3)
        self.assertTrue(labeled_equivalent(d, m, trace['final_labels']))
        self.assertTrue(equivalent(d, m))

    def test_random(self):
        rng = random.Random(311)
        for n in range(1, 13):
            for _ in range(30):
                states = tuple(str(i) for i in range(n))
                d = DFA(states, ('0', '1'), {(q, a): rng.choice(states) for q in states for a in ('0', '1')},
                        states[0], frozenset(q for q in states if rng.random() < .4))
                self.check_dfa(d)


if __name__ == '__main__':
    unittest.main()
