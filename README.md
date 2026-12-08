# knapsack-blitz-solver

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/sastra-wev/knapsack-blitz-solver/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/sastra-wev/knapsack-blitz-solver/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

An exact 0/1 knapsack solver for the make.fun bounty *0/1 Knapsack
Blitz: Fastest Solver Wins*. The program reads a batch of cases from
the only `.in` file in `/input` and writes one answer per case — the
largest total value of a subset of the items whose total weight is at
most the capacity — to the matching `.out` file in `/output`.

## How it works

Every case in the test data meets at least one of four bounds, so the
solver inspects each case and dispatches to an exact method that is
fast under a bound that case meets:

| Case shape | Method |
| --- | --- |
| Every usable item fits in the capacity | Sum their values |
| At most 30 usable items | Meet in the middle over Pareto frontiers |
| `n × W` is the smaller product | DP over capacities |
| `n × total value` is the smaller product | DP over values (least weight per value) |

Items heavier than the capacity and items worth 0 are discarded first;
they can never change the answer. The value DP's scan stops at the
total value reached so far — its cells are exact (least weight for
exactly that value, or unreachable), so nothing above the frontier can
be read profitably yet — while the capacity DP sweeps its whole row,
since its at-most cells propagate to every heavier cell. The scans are
plain loops, which benchmarked faster than whole-row slice
comprehensions for this update. Meet in the middle prunes each half's
subsets to the weight/value frontier before combining them with binary
search.

## Run it

```sh
# reads /input/<id>.in, writes /output/<id>.out
python3 main.py

# or point it elsewhere
MAKEFUN_INPUT_DIR=in MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Python 3.13, standard library only. Input and answers are plain
decimal integers; the output is one answer per line, in input order.
