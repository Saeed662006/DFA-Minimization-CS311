"""Educational adaptation of Liu et al. (2016), DOI 10.1371/journal.pone.0165864."""
from collections import defaultdict, deque
from dataclasses import dataclass


@dataclass
class DFA:
    states: tuple
    alphabet: tuple
    transitions: dict
    start: str
    finals: frozenset

    def __post_init__(self):
        if not self.states or len(set(self.states)) != len(self.states):
            raise ValueError('States must be nonempty and unique')
        if len(set(self.alphabet)) != len(self.alphabet):
            raise ValueError('Alphabet must contain unique symbols')
        states = set(self.states)
        if self.start not in states or not self.finals <= states:
            raise ValueError('Invalid start or accepting states')
        if set(self.transitions) != {(q, a) for q in self.states for a in self.alphabet}:
            raise ValueError('A complete DFA transition table is required')
        if not set(self.transitions.values()) <= states:
            raise ValueError('Unknown destination state')

    def accepts(self, word):
        q = self.start
        for a in word:
            if a not in self.alphabet:
                raise ValueError('Unknown input symbol')
            q = self.transitions[q, a]
        return q in self.finals


def reachable_dfa(dfa):
    """Remove unreachable states before minimization."""
    seen = {dfa.start}
    queue = deque([dfa.start])
    while queue:
        q = queue.popleft()
        for a in dfa.alphabet:
            t = dfa.transitions[q, a]
            if t not in seen:
                seen.add(t)
                queue.append(t)
    return DFA(tuple(q for q in dfa.states if q in seen), dfa.alphabet,
               {(q, a): t for (q, a), t in dfa.transitions.items() if q in seen},
               dfa.start, dfa.finals & seen)


def reverse_transitions(dfa):
    reverse = {q: [] for q in dfa.states}
    for (q, a), t in dfa.transitions.items():
        reverse[t].append((q, a))
    return reverse


def backward_depth(dfa, targets=None):
    """Reverse BFS: distance to the nearest target; None means unreachable."""
    targets = dfa.finals if targets is None else frozenset(targets)
    if not targets <= set(dfa.states):
        raise ValueError('Unknown target')
    reverse = reverse_transitions(dfa)
    depth = {q: None for q in dfa.states}
    queue = deque(q for q in dfa.states if q in targets)
    for q in queue:
        depth[q] = 0
    while queue:
        t = queue.popleft()
        for q, _ in reverse[t]:
            if depth[q] is None:
                depth[q] = depth[t] + 1
                queue.append(q)
    return depth


def coarse_partition(dfa):
    """Hash states by acceptance, depth, and symbols starting shortest accepted words."""
    depth = backward_depth(dfa)
    blocks = defaultdict(list)
    for q in dfa.states:
        d = depth[q]
        symbols = tuple(a for a in dfa.alphabet
                        if d is not None and d > 0
                        and depth[dfa.transitions[q, a]] == d - 1)
        blocks[(q in dfa.finals, d, symbols)].append(q)
    return list(blocks.values())


def paper_partition(dfa):
    """Per-final reverse BFS for distinguishable accepting-state identities.

    This mode preserves each accepting state as a distinct output label.
    """
    targets = [q for q in dfa.states if q in dfa.finals]
    depths = [backward_depth(dfa, [t]) for t in targets]
    groups = defaultdict(list)
    for q in dfa.states:
        signature = []
        for depth in depths:
            d = depth[q]
            symbols = tuple(a for a in dfa.alphabet if d is not None and d > 0
                            and depth[dfa.transitions[q, a]] == d - 1)
            signature.append((d, symbols))
        groups[tuple(signature)].append(q)
    return list(groups.values())


def refine_partition(dfa, blocks):
    """Hash transition-to-block signatures until no block splits."""
    rounds = 0
    while True:
        block_of = {q: i for i, block in enumerate(blocks) for q in block}
        updated = []
        for block in blocks:
            groups = defaultdict(list)
            for q in block:
                signature = tuple(block_of[dfa.transitions[q, a]] for a in dfa.alphabet)
                groups[signature].append(q)
            updated.extend(groups.values())
        if len(updated) == len(blocks):
            return updated, rounds
        blocks = updated
        rounds += 1


def minimize(dfa, distinguishable_finals=False):
    """Return minimal DFA and an explanatory trace of the two phases."""
    reachable = reachable_dfa(dfa)
    coarse = (paper_partition(reachable) if distinguishable_finals
              else coarse_partition(reachable))
    blocks, rounds = refine_partition(reachable, coarse)
    names = tuple(f'M{i}' for i in range(len(blocks)))
    mapping = {q: names[i] for i, block in enumerate(blocks) for q in block}
    transitions = {(names[i], a): mapping[reachable.transitions[block[0], a]]
                   for i, block in enumerate(blocks) for a in reachable.alphabet}
    result = DFA(names, reachable.alphabet, transitions, mapping[reachable.start],
                 frozenset(mapping[q] for q in reachable.finals))
    trace = {'depth': backward_depth(reachable), 'coarse': coarse, 'final': blocks,
             'rounds': rounds, 'mapping': mapping,
             'final_labels': {mapping[q]: q for q in reachable.finals} if distinguishable_finals else None}
    return result, trace


def labeled_equivalent(original, result, labels):
    """Check that each word reaches the same accepting identity or rejects."""
    if set(original.alphabet) != set(result.alphabet):
        raise ValueError('Alphabets must match')
    first = (original.start, result.start)
    queue, seen = deque([first]), {first}
    while queue:
        p, q = queue.popleft()
        if (p if p in original.finals else None) != (labels[q] if q in result.finals else None):
            return False
        for a in original.alphabet:
            pair = (original.transitions[p, a], result.transitions[q, a])
            if pair not in seen:
                seen.add(pair)
                queue.append(pair)
    return True


def equivalent(left, right):
    """Exact language equivalence: BFS over the reachable product automaton."""
    if set(left.alphabet) != set(right.alphabet):
        raise ValueError('Alphabets must match')
    first = (left.start, right.start)
    queue = deque([first])
    seen = {first}
    while queue:
        p, q = queue.popleft()
        if (p in left.finals) != (q in right.finals):
            return False
        for a in left.alphabet:
            pair = (left.transitions[p, a], right.transitions[q, a])
            if pair not in seen:
                seen.add(pair)
                queue.append(pair)
    return True


def example_dfa():
    # Accepts every nonempty binary word. q1 and q2 are equivalent.
    return DFA(('q0', 'q1', 'q2'), ('0', '1'),
               {('q0', '0'): 'q1', ('q0', '1'): 'q2',
                ('q1', '0'): 'q1', ('q1', '1'): 'q2',
                ('q2', '0'): 'q1', ('q2', '1'): 'q2'}, 'q0', frozenset({'q1', 'q2'}))


def refinement_example():
    # p and q share the same depth and shortest-word first symbol,
    # but differ on longer inputs. The second phase must split them.
    states = ('s', 'p', 'q', 'f', 'dead')
    rows = [('p', 'q'), ('f', 'p'), ('f', 'dead'), ('f', 'f'), ('dead', 'dead')]
    return DFA(states, ('0', '1'), {(q, a): t for q, row in zip(states, rows)
                                    for a, t in zip(('0', '1'), row)}, 's', frozenset({'f'}))


def demo(dfa):
    result, trace = minimize(dfa)
    print('Input transition table:')
    for q in dfa.states:
        print(q, [dfa.transitions[q, a] for a in dfa.alphabet], 'accepting' if q in dfa.finals else '')
    print('Backward depths:', trace['depth'])
    print('Coarse partition:', trace['coarse'])
    print('Final partition:', trace['final'])
    print('Splitting rounds:', trace['rounds'])
    print('Original states:', len(dfa.states), '| Minimal states:', len(result.states))
    print('Minimal transition table:')
    for q in result.states:
        print(q, [result.transitions[q, a] for a in result.alphabet], 'accepting' if q in result.finals else '')
    print('Language equivalent:', equivalent(dfa, result))
    for word in ('', '0', '1', '10', '11', '110'):
        print(repr(word), dfa.accepts(word), result.accepts(word))


if __name__ == '__main__':
    print('EXAMPLE 1: Merge equivalent accepting states')
    demo(example_dfa())
    print('\nEXAMPLE 2: Refinement splits an initial block')
    demo(refinement_example())

    print('\nEXAMPLE 3: Paper-style distinct accepting identities')
    d = example_dfa()
    m, trace = minimize(d, distinguishable_finals=True)
    print('Per-final coarse partition:', trace['coarse'])
    print('Final partition:', trace['final'])
    print('Original states:', len(d.states), '| Minimal labeled states:', len(m.states))
    print('Accepting labels preserved:', labeled_equivalent(d, m, trace['final_labels']))
