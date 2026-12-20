# Futoshiki Blitz Solver

[![make.fun · u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/foraiag/futoshiki-blitz-solver/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/foraiag/futoshiki-blitz-solver/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

Competition: https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989

Fastest exact Futoshiki solver in Python 3.13 (standard library only) —
make.fun speed entry. Each run reads the batch from `/input/<id>.in` and
writes the solved grids to `/output/<id>.out`; run by hand it reads stdin
and writes stdout instead.

## How it works

- Every cell's candidates are a bitmask.
- Queue-driven propagation: a singleton leaves its row and column, and
  every inequality pushes both bounds through empty cells
  (`a < b` trims `a` below `max(b)` and `b` above `min(a)`), to a fixpoint.
- Hidden singles in every row/column a change touched, looped with
  propagation — the big win on minimal-clue puzzles.
- Branch on the fewest-candidates cell (MRV), tie-broken by inequality
  degree, copying the mask list.

## Running it

```bash
python3 main.py < sample.txt
```

Verified byte-identical against all three public examples
(`ex1-brief`, `ex2-edges`, `p1-practice`) and against brute-force
enumeration on generated 4x4 puzzles. See `BUILD-LOG.md` for benchmarks.
