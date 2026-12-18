[![make.fun](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447.svg)](https://make.fun/c/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/ruofanliu2027-cyber/makefun-maze-fast/rank.svg)](https://make.fun/c/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/ruofanliu2027-cyber/makefun-maze-fast/reward.svg)](https://make.fun/c/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)

# Fastest Python 3.13 Maze Shortest-Path Solver

Entry for the make.fun bounty above. `main.py` reads the mazes from
`/input/<id>.in` (several mazes per file, separated by one empty line)
and writes one shortest-path length per maze to `/output/<id>.out`
(-1 when the exit is unreachable).

Algorithm: a hybrid breadth-first search. Open/random mazes use a
bit-parallel BFS over Python big integers (one bit per cell, the
newline column acting as a wall bit so shifts never wrap rows).
Corridor mazes (perfect/looped, about half walls, detected from a
sampled wall share) use a level-by-level cell BFS on a byte grid.
If a bit-parallel frontier turns sparse mid-search, the unreached
mask is expanded into a byte grid and the search finishes cell by
cell from the current frontier. One-row/one-column mazes are answered
directly. Python 3.13 standard library only.
