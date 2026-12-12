# DFA Minimization Using Backward Depth Information

CS311 — Phase 2 | Educational Python implementation

## Research reference
Liu, D., Huang, Z., Zhang, Y., Guo, X., & Su, S. (2016). Efficient Deterministic Finite Automata Minimization Based on Backward Depth Information. PLOS ONE, 11(11), e0165864. DOI: https://doi.org/10.1371/journal.pone.0165864

## Overview
The method reduces reachable states by grouping equivalent states. First, reverse BFS computes shortest distances to accepting targets. Hash-based grouping produces a coarse partition. Next, transition signatures refine each block until stable. A new DFA is constructed from the final blocks. The implementation includes an exact product-automaton equivalence checker.

## Run
Requires Python 3.10+; no external packages.

```sh
python dfa.py
python -m unittest -v
```

The demo prints input and output transition tables, backward distances, both partitions, and equivalence results. Edit the example constructors or instantiate `DFA(states, alphabet, transitions, start, finals)` with a complete table.

## Functions
- `reachable_dfa`: removes unreachable states.
- `reverse_transitions`: builds predecessor lists.
- `backward_depth`: reverse BFS from a set of targets (or all accepting states).
- `coarse_partition`: hashes ordinary DFA shortest acceptance signatures.
- `paper_partition`: intersects per-final depth/symbol partitions for distinct accepting identities.
- `refine_partition`: splits blocks by destination block signatures until stable.
- `minimize`: constructs the quotient and trace. Pass `distinguishable_finals=True` for paper-style distinct accepting identities.
- `equivalent`: exact Boolean language equivalence.
- `labeled_equivalent`: exact preservation of distinct accepting identities.

## Simplifications and differences from the paper
- The paper uses separate accepting targets and discusses distinguishable accepting states. Treating every accepting identity as distinct can over-partition an ordinary Boolean DFA (e.g., two equivalent accepting states). Therefore the default mode uses distance to the nearest accepting state and all symbols that can begin a shortest accepted word. This is a safe coarser initial partition: equivalent states have identical accepted suffix languages and therefore identical shortest-word signatures. The paper-style option uses separate reverse BFS for each accepting target and preserves the accepting identities as output labels; it is not necessarily minimal under ordinary Boolean acceptance.
- In the paper-style option the shortest-path symbol set is used rather than selecting the paper's lexicographic BFS path symbol. Both modes use Python tuple keys and dictionary equality (hash collisions do not imply equivalence), not the paper's XOR hash and separate collision inspection.
- Refinement uses synchronous passes rather than the paper's depth-ordered schedule. Only complete finite DFAs are supported. Unreachable states are removed first.
- Tests use educational synthetic inputs, not the original Table 1 or experimental workload. No reproduction of the paper's performance comparisons or linear-time claims is asserted.
- For n states, alphabet size a, f accepting targets, reverse BFS takes O(n + na) per target. Default coarse partition needs one such traversal; paper-style uses f traversals (and additional signatures). Each refinement pass visits O(na) entries, and there may be up to n passes. Dictionary operations are expected constant time per fixed-size key; constructing/hashing signatures depends on their length.

## Tests and sample results
`sample_output.txt` contains three worked examples. The ordinary merge example reduces 3 states to 2; a second example demonstrates a split during refinement; the paper-style labeled example preserves 3 distinct output states. `test_results.txt` contains the executed unit-test log. Tests compare ordinary minimized state counts against independent table-filling and check exact language equivalence, including 360 seeded random DFAs. They also check a distinct-final identity example. These are local test results, not an instructor acceptance or proof of the paper's exact implementation.

## Academic acknowledgment
This study implementation and draft documentation were prepared with AI assistance. Review, understand, independently validate and adapt the code in accordance with the course's individual-work rules, and disclose external assistance as required. Do not claim unperformed experiments or independent authorship.
