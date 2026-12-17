# Futoshiki Blitz: Fastest Inequality Grid Solver

[![make.fun · u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![make.fun rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/X3070968507/makefun-futoshiki-blitz-1413/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![make.fun reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/X3070968507/makefun-futoshiki-blitz-1413/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

Entry for the [make.fun](https://make.fun) bounty
[Futoshiki Blitz: Fastest Inequality Grid Solver](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989).

`main.py` reads a batch of Futoshiki puzzles (T puzzles, each N×N with
4 ≤ N ≤ 8, givens, and K inequality constraints `r1 c1 r2 c2` meaning
`grid[r1][c1] < grid[r2][c2]`) from `/input/<id>.in` and writes the
solved grids to `/output/<id>.out`. With no input files present it
falls back to stdin → stdout for local checks:

```sh
python3 main.py < sample.txt
```

## Approach

- Candidate bitmask per cell.
- Queue-driven propagation: a singleton value leaves its row and
  column; each inequality trims the smaller cell below the larger
  cell's maximum candidate and the larger cell above the smaller
  cell's minimum candidate, so bounds travel through chains of
  empty cells (longest-chain bounds) instead of only being checked
  against filled cells.
- MRV branching on the undecided cell with the fewest candidates.

Output files are written with mode `0644`.

## License

MIT — see [LICENSE](LICENSE).

Built for [make.fun](https://make.fun).
