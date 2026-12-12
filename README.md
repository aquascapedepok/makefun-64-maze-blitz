[![make.fun](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![make.fun rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/aquascapedepok/makefun-64-maze-blitz/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![make.fun reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/aquascapedepok/makefun-64-maze-blitz/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

# makefun-64-maze-blitz

64-Maze Blitz: Fastest Python Solver Wins.

Entrypoint: `main.py` (Python 3.13, standard library only). No build step;
make.fun runs it once per test, reading `/input/<id>.in` and writing
`/output/<id>.out`.

Algorithm: exact bitset BFS. Each maze becomes one big-integer bitboard
with wall-padded rows, so expanding a BFS layer is four C-level shifts and
a mask; rows become bits via bytes translation plus `int(..., 2)`, no
per-cell parsing. Long thin corridors switch to a flat BFS seeded from the
bitset frontier after 16 layers. Unreachable exits print `-1`.

Test evidence: kit grade-local 3/3, score 100; 1,824 random mazes checked
against an independent plain-BFS reference plus edge/snake cases.
Benchmark on maximum shapes (250,000 cells): 64 mazes 62x63 open ~13 ms,
17 mazes 120x120 open ~20 ms, snake corridor ~51 ms median locally, well
under the 0.75 s per-test cap.

Entered on make.fun as @aquascapedepok.
